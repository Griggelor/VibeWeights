"""Stage complete DIRECT material before generating new independent evaluation."""
import argparse
import json
import time
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.reachability_weights import stage,ReachabilityWeights,encode_input,STEPS
from vibeweights.reachability_direct_evaluation import generate,audit,SEEDS,SPLITS
from vibeweights.reachability_baselines import relabel,score
from vibeweights.reachability_protocol import closure_oracle,encode

def require(ok,why):
    if not ok:raise ContractError(why)
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    root=parser.parse_args().output.resolve();root.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(2);start=time.perf_counter()
    pins={name:stage(root/name,id=name,variant=variant) for name,variant in
        (("direct","direct"),("clone","direct"),("random","random"),("zero","zero"))}
    cores={name:ReachabilityWeights(root/name,expected_sha256=sha) for name,sha in pins.items()}
    require(cores["direct"].m["weights_sha256"]==cores["clone"].m["weights_sha256"],"exact rebuild")
    require(all(v.data_ptr()!=cores["clone"].t[k].data_ptr() for k,v in cores["direct"].t.items()),"private material")
    # Compiler and weight staging are completed without data or oracle labels.
    data=generate();protocol=audit(data);rows=data["rows"]
    p=[r["payload"] for r in rows];q=[relabel(r["payload"],seed=r["seed"],graph_id=r["pair_id"]) for r in rows]
    require(all(closure_oracle(v)==r["expected"] for v,r in zip(q,rows)),"relabel oracle invariance")
    x=torch.stack([encode_input(v) for v in p]);z=torch.stack([encode_input(v) for v in q])
    def predict(core,values,steps):
        return [v for i in range(0,len(values),128) for v in core.predict(values[i:i+128],steps=steps)]
    results={};predictions={};timings={}
    for name,core,steps in [(k,v,STEPS) for k,v in cores.items()]+[("one_step",cores["direct"],1)]:
        tick=time.perf_counter();a=predict(core,x,steps);b=predict(core,z,steps)
        predictions[name]={"original":a,"relabel":b};results[name]={}
        for seed in SEEDS:
            results[name][str(seed)]={}
            for sp in SPLITS:
                idx=[i for i,r in enumerate(rows) if r["seed"]==seed and r["split"]==sp]
                results[name][str(seed)][sp]=score([rows[i] for i in idx],[a[i] for i in idx],[b[i] for i in idx],pair_key="pair_id")
        timings[name]=time.perf_counter()-tick
    expected=[r["expected"] for r in rows]
    direct=predictions["direct"];clone=predictions["clone"]
    require(direct["original"]==direct["relabel"]==expected and clone==direct,"DIRECT exact functional gate")
    require(predictions["one_step"]["original"]==predictions["zero"]["original"]==[0]*len(rows),"causal recurrence and zero controls")
    require(predictions["random"]["original"]!=expected and predictions["random"]["relabel"]!=expected,"random control cannot equal reference")
    # New instance, exact material reload without any recipe or fit invocation.
    reloaded=ReachabilityWeights(root/"direct",expected_sha256=pins["direct"])
    require(predict(reloaded,x,STEPS)==expected,"cold reconstruction")
    chain=encode_input(encode(12,[(i,i+1) for i in range(11)],0,11)).unsqueeze(0)
    require(reloaded.predict(chain,steps=10)==[0] and reloaded.predict(chain)==[1],"11-step path")
    for core in cores.values():core.assert_live()
    aggregate={name:{sp:{k:sum(v[str(seed)][sp][k] for seed in SEEDS) for k in v[str(SEEDS[0])][sp]}
        for sp in SPLITS} for name,v in results.items()}
    report={"status":"DIRECT_REFERENCE_PASS","protocol":protocol,"contract":"direct-recurrent-reachability-experiment-v1",
        "pins":pins,"weights_sha256":{k:v.m["weights_sha256"] for k,v in cores.items()},"results":results,
        "aggregate":aggregate,"prediction_sha256":_hash(predictions),"zero_training_examples":True,
        "exact_clone_rebuild":True,"cold_reload":True,"eleven_step_path":True,"all_original_and_relabel_correct":True,
        "workload":cores["direct"].workload(batch=1),"timings":timings,"elapsed_seconds":time.perf_counter()-start,
        "scope":"standalone formal DIRECT reference; not acquired, imported, population-admitted or private-final competence"}
    _write(root/"fixtures.json",data);_write(root/"predictions.json",predictions);_write(root/"report.json",report)
    print(json.dumps({k:v for k,v in report.items() if k!="results"},indent=2))
if __name__=="__main__":main()
