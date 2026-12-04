"""Frozen Olmicro receiver: matched grammar diversity with equal labels."""
import argparse
import json
import random
import time
from pathlib import Path
import torch
import torch.nn.functional as F
from safetensors.torch import save_file,load_file
from vibeweights.abi import ContractError
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.fragment_adapters import pool_latent
from vibeweights.olmicro_native import NativeOlmicroPrefix
from vibeweights.olmicro_social import MATERIAL_SHA,TARGET_TOKENIZER_SHA
from vibeweights.olmicro_reference import MAX_TOKENS
from vibeweights.semantic_template_diversity import fixtures,SPLITS
from vibeweights.reachability_baselines import fit_ridge,evaluate
POOL="token-l2-mean-v1"
def require(ok,why):
    if not ok:raise ContractError(why)
def assess(rows,pred):
    report={}
    for sp in SPLITS:
        idx=[i for i,r in enumerate(rows) if r["split"]==sp];pairs={}
        for i in idx:pairs.setdefault(rows[i]["pair_id"],[]).append(pred[i]==rows[i]["expected"])
        report[sp]={"cases":len(idx),"correct":sum(pred[i]==rows[i]["expected"] for i in idx),
            "pairs":len(pairs),"complete_pairs":sum(all(v) for v in pairs.values())}
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--olmicro-data",type=Path,required=True);parser.add_argument("--olmicro-pins",type=Path,required=True)
    a=parser.parse_args();root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    start=time.perf_counter();d=fixtures();_write(root/"fixtures.json",d)
    practice={arm:[r for p in d["practice"] for r in p[arm]] for arm in ("single","mixed")}
    held=d["held"];texts=sorted({r["text"] for r in practice["single"]+practice["mixed"]+held});idx={v:i for i,v in enumerate(texts)}
    from tokenizers import Tokenizer
    tokpath=a.olmicro_data/"model/tokenizer.json";require(digest(tokpath)==TARGET_TOKENIZER_SHA,"Olmicro tokenizer pin")
    tok=Tokenizer.from_file(str(tokpath));tok.no_padding();tok.no_truncation()
    ids=[tok.encode(v,add_special_tokens=False).ids for v in texts]
    require(all(1<=len(x)<=MAX_TOKENS and tok.decode(x,skip_special_tokens=False)==v for x,v in zip(ids,texts)),"exact text transport")
    pins=json.loads(a.olmicro_pins.read_text());receipt=json.loads((a.olmicro_data/"source-receipt.json").read_text())
    require(receipt["revision"]==pins["revision"] and receipt["files"]==pins["files"],"Olmicro source pin")
    k=NativeOlmicroPrefix.from_source(a.olmicro_data/"model",receipt,root/"olmicro.safetensors",device="cpu")
    require(k.sha256==MATERIAL_SHA,"Olmicro native pin")
    with torch.inference_mode():
        x=torch.stack([pool_latent(k.forward(torch.tensor([v],dtype=torch.long))[-1],POOL) for v in ids])
        c=k.config
        z=torch.stack([pool_latent(k._norm(F.embedding(torch.tensor([v]),k._t["embed_tokens.weight"])*c.scale,"embed_norm",c.embed_eps),POOL) for v in ids])
    k.assert_live();work={"tokens":sum(map(len,ids)),"block_token_visits":5*sum(map(len,ids)),"owned_weight_bytes":k.parameter_bytes};k.release_weights()
    save_file({"native":x.contiguous(),"embedding":z.contiguous()},str(root/"features.safetensors"))
    results={};predictions={};weights={}
    held_idx=[idx[r["text"]] for r in held]
    for arm,rows in practice.items():
        labels=[r["expected"] for r in rows];training=[idx[r["text"]] for r in rows]
        for mode,features in (("native",x),("embedding",z),("shuffled",x)):
            y=list(labels)
            if mode=="shuffled":random.Random(158007).shuffle(y)
            w,b=fit_ridge(features[training],y);name=arm+"-"+mode
            pred=evaluate(w,b,features[held_idx]);results[name]=assess(held,pred);predictions[name]=pred
            weights[name+".w"]=w.contiguous();weights[name+".b"]=b.reshape(1).contiguous()
    save_file(weights,str(root/"heads.safetensors"));reloaded=load_file(str(root/"heads.safetensors"))
    require(set(reloaded)==set(weights) and all(torch.equal(v,reloaded[key]) for key,v in weights.items()),"head reload")
    gates={}
    for arm in practice:
        gates[arm]={}
        for sp in SPLITS:
            a=results[arm+"-native"][sp];controls=[results[arm+"-"+m][sp] for m in ("embedding","shuffled")]
            gates[arm][sp]={"competent":a["correct"]>=24 and a["complete_pairs"]>=8,
                "above_controls":a["correct"]>=max(v["correct"] for v in controls)+3 and a["complete_pairs"]>max(v["complete_pairs"] for v in controls)}
    m=results["mixed-native"];s=results["single-native"]
    diversity={"all_mixed_splits":all(all(v.values()) for v in gates["mixed"].values()),
        "unseen_template_gain":m["unseen_template"]["correct"]>=s["unseen_template"]["correct"]+5 and m["unseen_template"]["complete_pairs"]>=s["unseen_template"]["complete_pairs"]+2,
        "retention":all(m[sp]["correct"]>=s[sp]["correct"]-2 and m[sp]["complete_pairs"]>=s[sp]["complete_pairs"]-1 for sp in ("holdout","lexical_ood"))}
    report={"status":"COMPLETED","contract":"olmicro-template-diversity-v1","dataset_sha256":_hash(d),
        "prediction_sha256":_hash(predictions),"feature_material_sha256":digest(root/"features.safetensors"),"head_material_sha256":digest(root/"heads.safetensors"),
        "practice_cases_per_arm":48,"held_cases":128,"unique_encoded_texts":len(texts),"results":results,"gates":gates,"diversity_gates":diversity,"diversity_pass":all(diversity.values()),
        "source":{"material_sha256":MATERIAL_SHA,"revision":receipt["revision"],"pooling":POOL,"depth":5},"work":work,"elapsed_seconds":time.perf_counter()-start,
        "scope":"fixed equal-label template exposure, frozen receiver, no bridge training or general semantic competence claim"}
    _write(root/"predictions.json",predictions);_write(root/"report.json",report);print(json.dumps(report,indent=2))
if __name__=="__main__":main()
