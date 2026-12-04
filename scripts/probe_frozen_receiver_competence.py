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
from vibeweights.semantic_transfer_protocol import SPLITS
from vibeweights.semantic_receiver_probe import fixtures,views,MODES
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
    start=time.perf_counter();data=fixtures();_write(root/"fixtures.json",data)
    rows=data["rows"];texts=[r["text"] for r in rows]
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
    def extract_views(name,ids,fn):
        with torch.inference_mode():
            cache=[views(fn(v)) for v in ids]
        for mode in MODES:representations[name+"-"+mode]=torch.stack([x[mode] for x in cache])
    def qembed(v):return F.embedding(torch.tensor([v]),enc.embedding)
    extract_views("qwen",qi,lambda v:enc.span.forward(qembed(v)))
    extract_views("qwen_embedding",qi,qembed)
    require(before==[p._version for l in enc.span.layers for p in l.parameters()],"Qwen weights changed")
    sources["qwen"]=enc.ref
    work["qwen"]={"tokens":sum(map(len,qi)),"block_token_visits":4*sum(map(len,qi)),"owned_weight_bytes":enc.core_bytes+enc.embedding_bytes}
    del enc;gc.collect()
    pins=json.loads(a.olmicro_pins.read_text());receipt=json.loads((a.olmicro_data/"source-receipt.json").read_text())
    require(receipt["revision"]==pins["revision"] and receipt["files"]==pins["files"],"Olmicro source pin")
    k=NativeOlmicroPrefix.from_source(a.olmicro_data/"model",receipt,root/"olmicro.safetensors",device="cpu")
    require(k.sha256==MATERIAL_SHA,"Olmicro native pin")
    extract_views("olmicro",oi,lambda v:k.forward(torch.tensor([v],dtype=torch.long))[-1])
    c=k.config
    extract_views("olmicro_embedding",oi,lambda v:k._norm(F.embedding(torch.tensor([v]),k._t["embed_tokens.weight"])*c.scale,"embed_norm",c.embed_eps))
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
    for name,x in representations.items():evaluate_head(name,x,x)
    # No receiver model or pooling selected from this public evaluation.
    save_file(tensors,str(root/"heads.safetensors"))
    restored=load_file(str(root/"heads.safetensors"))
    require(set(restored)==set(tensors) and all(torch.equal(v,restored[key]) for key,v in tensors.items()),"head material reload")
    screens={}
    for family in ("qwen","olmicro"):
        for mode in MODES:
            name=family+"-"+mode;gates={}
            for sp,n in SPLITS.items():
                if sp=="practice":continue
                a=results[name][sp];c=results[family+"_embedding-"+mode][sp]
                gates[sp]={"competent":a["correct"]>=24 and a["complete_pairs"]>=8,
                    "above_embedding":a["correct"]>=c["correct"]+3 and a["complete_pairs"]>c["complete_pairs"]}
            screens[name]={"splits":gates,"passes":all(all(v.values()) for v in gates.values())}
    report={"status":"COMPLETED","contract":"frozen-receiver-competence-v1","dataset_sha256":_hash(data),
        "prediction_sha256":_hash(predictions),"feature_material_sha256":digest(root/"features.safetensors"),
        "head_material_sha256":digest(root/"heads.safetensors"),"sources":sources,"work":work,
        "practice_cases":48,"held_cases":96,"results":results,"screens":screens,"elapsed_seconds":time.perf_counter()-start,
        "scope":"new disjoint vocabulary, fixed mean/last/three contiguous token-bin pooling; frozen features and matched embedding controls; no bridge fitting or general competence claim"}
    _write(root/"predictions.json",predictions);_write(root/"report.json",report);print(json.dumps(report,indent=2))
if __name__=="__main__":main()
