"""Actual frozen Qwen/Olmicro functional readout transfer; bounded R2 screen."""
import argparse
import gc
import json
import shutil
import time
from pathlib import Path
import torch
import torch.nn.functional as F
from safetensors.torch import save_file,load_file
from vibeweights.abi import ContractError
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_hash,_write
from vibeweights.fragment_adapters import FrozenPrefix,pool_latent
from vibeweights.olmicro_native import NativeOlmicroPrefix
from vibeweights.olmicro_social import MATERIAL_SHA,TARGET_TOKENIZER_SHA
from vibeweights.olmicro_reference import MAX_TOKENS
from vibeweights.semantic_anchor_bridge import fit_bridge,project,material
from vibeweights.semantic_transfer_protocol import generate,SPLITS
from vibeweights.reachability_baselines import fit_ridge,evaluate
QWEN_TOKENIZER="c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539"
POOL="token-l2-mean-v1"
def require(ok,why):
    if not ok:raise ContractError(why)
def assess(rows,pred):
    report={}
    for sp,n in SPLITS.items():
        idx=[i for i,r in enumerate(rows) if r["split"]==sp];pairs={}
        for i in idx:pairs.setdefault(rows[i]["pair_id"],[]).append(pred[i]==rows[i]["expected"])
        report[sp]={"cases":len(idx),"correct":sum(pred[i]==rows[i]["expected"] for i in idx),
            "pairs":len(pairs),"complete_pairs":sum(all(v) for v in pairs.values())}
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--olmicro-data",type=Path,required=True);parser.add_argument("--olmicro-pins",type=Path,required=True)
    a=parser.parse_args();root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    start=time.perf_counter();data=generate();_write(root/"fixtures.json",data)
    rows=data["rows"];texts=data["anchors"]+[r["text"] for r in rows]
    from huggingface_hub import snapshot_download
    from tokenizers import Tokenizer
    src=Path(snapshot_download(MODEL_ID,revision=REVISION,allow_patterns=["config.json","model.safetensors","LICENSE","tokenizer.json"]))
    require(digest(src/"tokenizer.json")==QWEN_TOKENIZER,"Qwen tokenizer pin")
    extract(src,root/"qwen",model_id=MODEL_ID,revision=REVISION,origin="PRETRAINED",scales=[6,8,16])
    store=FragmentStore(root/"qwen",device="cpu",max_tokens=64)
    qt=Tokenizer.from_file(str(src/"tokenizer.json"));qt.no_padding();qt.no_truncation()
    otpath=a.olmicro_data/"model/tokenizer.json";require(digest(otpath)==TARGET_TOKENIZER_SHA,"Olmicro tokenizer pin")
    ot=Tokenizer.from_file(str(otpath));ot.no_padding();ot.no_truncation()
    def tokens(t,max_tokens):
        ids=[t.encode(s,add_special_tokens=False).ids for s in texts]
        require(all(1<=len(v)<=max_tokens and t.decode(v,skip_special_tokens=False)==s for v,s in zip(ids,texts)),"exact text transport")
        return ids
    qi=tokens(qt,64);oi=tokens(ot,MAX_TOKENS)
    representations={};sources={};work={}
    enc=FrozenPrefix(store,4,mode="pretrained",pooling=POOL)
    before=[p._version for l in enc.span.layers for p in l.parameters()]
    with torch.inference_mode():
        representations["qwen"]=torch.stack([enc.features(v) for v in qi])
        representations["qwen_embedding"]=torch.stack([pool_latent(F.embedding(torch.tensor([v]),enc.embedding),POOL) for v in qi])
    require(before==[p._version for l in enc.span.layers for p in l.parameters()],"Qwen weights changed")
    sources["qwen"]=enc.ref
    work["qwen"]={"tokens":sum(map(len,qi)),"block_token_visits":4*sum(map(len,qi)),"owned_weight_bytes":enc.core_bytes+enc.embedding_bytes}
    del enc;gc.collect()
    pins=json.loads(a.olmicro_pins.read_text());receipt=json.loads((a.olmicro_data/"source-receipt.json").read_text())
    require(receipt["revision"]==pins["revision"] and receipt["files"]==pins["files"],"Olmicro source pin")
    k=NativeOlmicroPrefix.from_source(a.olmicro_data/"model",receipt,root/"olmicro.safetensors",device="cpu")
    require(k.sha256==MATERIAL_SHA,"Olmicro native pin")
    with torch.inference_mode():
        representations["olmicro"]=torch.stack([pool_latent(k.forward(torch.tensor([v],dtype=torch.long))[-1],POOL) for v in oi])
        c=k.config
        representations["olmicro_embedding"]=torch.stack([pool_latent(k._norm(F.embedding(torch.tensor([v]),k._t["embed_tokens.weight"])*c.scale,"embed_norm",c.embed_eps),POOL) for v in oi])
    k.assert_live();sources["olmicro"]={"material_sha256":k.sha256,"revision":receipt["revision"],"depth":5}
    work["olmicro"]={"tokens":sum(map(len,oi)),"block_token_visits":5*sum(map(len,oi)),"owned_weight_bytes":k.parameter_bytes}
    k.release_weights();del k;gc.collect()
    # Persist the frozen feature matrix before any supervised task fit.
    save_file({n:x.contiguous() for n,x in representations.items()},str(root/"features.safetensors"))
    fit_idx=[i for i,r in enumerate(rows) if r["split"]=="practice"];labels=[rows[i]["expected"] for i in fit_idx]
    results={};predictions={};bridge_records={};tensors={}
    def evaluate_head(name,training,testing):
        w,b=fit_ridge(training[fit_idx],labels)
        pred=evaluate(w,b,testing)
        results[name]=assess(rows,pred);predictions[name]=pred
        tensors[name+".head.w"]=w.contiguous();tensors[name+".head.b"]=b.reshape(1).contiguous()
    for name,x in representations.items():evaluate_head("native-"+name,x[64:],x[64:])
    # Receiver head always fits receiver practice only. Bridges fit ONLY the
    # first64 unlabeled paired anchors; source task features never enter fit.
    for source,target in (("qwen","olmicro"),("olmicro","qwen")):
        x=representations[source];y=representations[target];prefix=source+"-to-"+target
        for mode in ("ridge","relative","wrong-anchors","random","embedding"):
            u=representations[source+"_embedding"] if mode=="embedding" else x
            bridge=fit_bridge(u[:64],y[:64],mode=mode)
            name=prefix+"-"+mode
            training=project(bridge,y[64:],side="target");testing=project(bridge,u[64:])
            evaluate_head(name,training,testing)
            # Same receiver head coefficients for every raw receiver-space arm.
            if mode!="relative":
                require(torch.equal(tensors[name+".head.w"],tensors["native-"+target+".head.w"])
                    and torch.equal(tensors[name+".head.b"],tensors["native-"+target+".head.b"]),"receiver head changed")
            for key,v in material(bridge).items():tensors[name+".bridge."+key]=v
            bridge_records[name]={"mode":mode,"anchor_examples":64,"task_labels_in_bridge":0,
                "material_coefficients":sum(v.numel() for v in material(bridge).values()),
                "source_width":u.shape[1],"target_width":y.shape[1]}
    save_file(tensors,str(root/"bridges-and-heads.safetensors"))
    restored=load_file(str(root/"bridges-and-heads.safetensors"))
    require(set(restored)==set(tensors) and all(torch.equal(v,restored[key]) for key,v in tensors.items()),"bridge material reload")
    screens={}
    for source,target in (("qwen","olmicro"),("olmicro","qwen")):
        prefix=source+"-to-"+target
        for mode in ("ridge","relative"):
            name=prefix+"-"+mode;gates={}
            for sp,n in SPLITS.items():
                if sp=="practice":continue
                native=results["native-"+target][sp];a=results[name][sp]
                controls=[results[prefix+"-"+v][sp] for v in ("wrong-anchors","random","embedding")]
                gates[sp]={"receiver_competent":native["correct"]>=24 and native["complete_pairs"]>=8,
                    "transfer_competent":a["correct"]>=24 and a["complete_pairs"]>=8,
                    "above_controls":a["correct"]>=max(c["correct"] for c in controls)+3 and a["complete_pairs"]>max(c["complete_pairs"] for c in controls),
                    "at_least_source_native":a["correct"]>=results["native-"+source][sp]["correct"]}
            screens[name]={"splits":gates,"passes":all(all(v.values()) for v in gates.values())}
    report={"status":"COMPLETED","contract":"qwen-olmicro-anchor-transfer-v1","dataset_sha256":_hash(data),
        "prediction_sha256":_hash(predictions),"feature_material_sha256":digest(root/"features.safetensors"),
        "bridge_material_sha256":digest(root/"bridges-and-heads.safetensors"),"sources":sources,"work":work,"bridge_records":bridge_records,
        "anchor_count":64,"practice_cases":48,"held_cases":96,"results":results,"screens":screens,"elapsed_seconds":time.perf_counter()-start,
        "scope":"frozen pooled natural-language features, receiver task head trained on48 receiver labels only; unlabeled paired anchors, no private final, no actual population admission or serial raw hidden-state transfer"}
    _write(root/"predictions.json",predictions);_write(root/"report.json",report);print(json.dumps(report,indent=2))
if __name__=="__main__":main()
