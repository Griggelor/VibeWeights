"""Fixed R1 exploratory baseline screen, not final competence acceptance."""
import argparse
import gc
import json
import random
import time
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_hash,_write
from vibeweights.fragment_adapters import FrozenPrefix,pool_latent
from vibeweights.q8_material import stage_q8_block
from vibeweights.q8_population import Q8NativePool
from vibeweights.reachability_protocol import generate,audit,model_input,bfs_oracle,closure_oracle,SEEDS
from vibeweights.reachability_baselines import (statistics,adjacency,relabel,fit_ridge,evaluate,score,
    DEPTH,POOLING,RIDGE,DATA_SHA,ARMS,TEST_SPLITS,GATE_SPLITS,ENCODER_ARMS)

def require(ok,why):
    if not ok:raise ContractError(why)

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--protocol",choices=("original","counterfactual"),default="original")
    args=parser.parse_args();root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(2);start=time.perf_counter()
    seeds=SEEDS;pair_key="graph_id";expected_sha=DATA_SHA;contract="r1-frozen-baselines-v1"
    if args.protocol=="counterfactual":
        from vibeweights.reachability_counterfactual import generate as generate_cf,audit as audit_cf,SEEDS as cf_seeds
        dataset=generate_cf();audit_report=audit_cf(dataset);seeds=cf_seeds;pair_key="pair_id"
        expected_sha="118986a6e236080d627d1cb1c5589bded159f1680bbd26f0242798d8d1ce664f";contract="r1-counterfactual-frozen-baselines-v1"
    else:dataset=generate();audit_report=audit(dataset)
    require(audit_report["dataset_sha256"]==expected_sha,"R1 dataset pin")
    rows=dataset["rows"];payloads=[model_input(r) for r in rows]
    permuted=[relabel(p,seed=r["seed"],graph_id=r[pair_key]) for p,r in zip(payloads,rows)]
    require(all(bfs_oracle(p)==closure_oracle(p)==r["expected"] for p,r in zip(permuted,rows)),"relabel oracle invariance")
    from huggingface_hub import snapshot_download
    src=Path(snapshot_download(MODEL_ID,revision=REVISION,allow_patterns=["config.json","model.safetensors","LICENSE"]))
    extract(src,root/"fragments",model_id=MODEL_ID,revision=REVISION,origin="PRETRAINED",scales=[6,8,16])
    store=FragmentStore(root/"fragments",device="cpu",max_tokens=128)
    result={};feature_records={};predictions={}
    def run_arm(name,fn,*,reference,shuffle=False):
        tick=time.perf_counter()
        x=torch.stack([fn(p) for p in payloads]);q=torch.stack([fn(p) for p in permuted])
        return assess(name,x,q,reference,tick,shuffle=shuffle)
    def assess(name,x,q,reference,tick,*,shuffle=False):
        require(x.shape==q.shape and len(x)==len(rows),"R1 feature shape")
        result[name]={};predictions[name]={}
        for seed in seeds:
            train=[i for i,r in enumerate(rows) if r["seed"]==seed and r["split"]=="practice"]
            y=[rows[i]["expected"] for i in train]
            if shuffle:random.Random(seed+140000).shuffle(y)
            w,b=fit_ridge(x[train],y)
            result[name][str(seed)]={};predictions[name][str(seed)]={}
            for split in TEST_SPLITS:
                idx=[i for i,r in enumerate(rows) if r["seed"]==seed and r["split"]==split]
                p=evaluate(w,b,x[idx]);t=evaluate(w,b,q[idx])
                result[name][str(seed)][split]=score([rows[i] for i in idx],p,t,pair_key=pair_key)
                predictions[name][str(seed)][split]=[{"case":rows[i]["case"],"prediction":u,"relabel_prediction":v} for i,u,v in zip(idx,p,t)]
        feature_records[name]={"reference":reference,"feature_width":x.shape[1],"trainable_coefficients":x.shape[1]+1,
            "features_sha256":_hash(x.tolist()),"relabel_features_sha256":_hash(q.tolist()),"elapsed_seconds":time.perf_counter()-tick}
        _write(root/"partial.json",{"status":"INCOMPLETE","completed_arms":list(result),"results":result,"feature_records":feature_records})
        print(name,json.dumps({s:result[name][s]["holdout"] for s in result[name]}),flush=True)
        return x,q
    run_arm("statistics",statistics,reference="12 local degree/count/index statistics")
    run_arm("adjacency",adjacency,reference="180 padded adjacency and query coordinates; no graph traversal")
    for mode,name in ENCODER_ARMS:
        enc=FrozenPrefix(store,DEPTH,mode=mode,pooling=POOLING)
        x,q=run_arm(name,enc.features,reference=enc.ref)
        if name=="pretrained":assess("shuffled_labels",x,q,enc.ref,time.perf_counter(),shuffle=True)
        del enc,x,q;gc.collect()
    pins={i:(root/"q8"/str(i),stage_q8_block(store,i,root/"q8"/str(i))) for i in range(DEPTH)}
    (root/"original-blocks").mkdir()
    for i in range(DEPTH):
        p=store.root/(store.manifest["blocks"][i]["sha256"]+".safetensors")
        p.rename(root/"original-blocks"/p.name)
    pool=Q8NativePool(store,separator=1,materials=pins);plan=[[0,DEPTH]]
    @torch.inference_mode()
    def features(p):return pool_latent(pool._encode(plan,p),POOLING).cpu()
    run_arm("pretrained_q8",features,reference={"plan":plan,"pooling":POOLING,"material":pool.material_source(plan)})
    pool.trim([])
    require(set(result)==set(ARMS),"all fixed arms evaluated")
    if pair_key=="pair_id":
        for seed in seeds:
            for split in TEST_SPLITS:
                st=result["statistics"][str(seed)][split]
                require(st["correct"]*2==st["cases"] and st["both_correct_graphs"]==0 and st["relabel_correct"]*2==st["cases"] and st["relabel_both_correct_graphs"]==0,"counterfactual statistical control invariant")
    aggregate={name:{split:{key:sum(per[str(seed)][split][key] for seed in SEEDS) for key in per[str(seeds[0])][split]} for split in TEST_SPLITS} for name,per in result.items()}
    # A descriptive, predeclared screen only. Public data are not final test.
    controls=("statistics","adjacency","embedding","random","shuffled_labels")
    screens={}
    for name in ("pretrained","pretrained_q8"):
        per={}
        for split in GATE_SPLITS:
            a=aggregate[name][split]
            best=max(aggregate[c][split]["correct"] for c in controls)
            best_pairs=max(aggregate[c][split]["both_correct_graphs"] for c in controls)
            per[split]={"minimum_case_correct":36,"minimum_graph_pairs_correct":12,"best_control_correct":best,
                "best_control_pairs_correct":best_pairs,"passes":a["correct"]>=36 and a["relabel_correct"]>=36
                    and a["both_correct_graphs"]>=12 and a["correct"]>=best+5 and a["both_correct_graphs"]>best_pairs
                    and all(result[name][str(seed)][split]["correct"]>=10 for seed in SEEDS)}
        screens[name]={"splits":per,"passes":all(v["passes"] for v in per.values())}
    report={"status":"COMPLETED","protocol":audit_report,"source":store.manifest["source"],
        "contract":contract,"transport":"literal numeric payload values used as Qwen token IDs; no language encoding or solution hints",
        "depth":DEPTH,"pooling":POOLING,"ridge":RIDGE,"practice_cases_per_seed":48,"fit_policy":"practice only; no tuning on any other split",
        "controls":list(controls),"results":result,"aggregate":aggregate,"screens":screens,"feature_records":feature_records,
        "prediction_sha256":_hash(predictions),"elapsed_seconds":time.perf_counter()-start,
        "scope":"public paired development screen, unequal feature widths/work, no private final evaluation, no managed admission or semantic transfer claim",
        **({"pair_unit":"two degree-matched graphs","pair_key":pair_key} if pair_key=="pair_id" else {})}
    _write(root/"predictions.json",predictions);_write(root/"report.json",report)
    print(json.dumps({"aggregate":aggregate,"screens":screens,"prediction_sha256":report["prediction_sha256"],
                      "elapsed_seconds":report["elapsed_seconds"]},indent=2))
if __name__=="__main__":main()
