"""Separate train and evaluation phases: teacher-free cold execution."""
import argparse
import json
import time
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.reachability_learned_gates import (teacher_examples,stage,LearnedReachability,
    SEEDS as FIT_SEEDS,MODES,MAX_EVAL)
from vibeweights.reachability_weights import ReachabilityWeights,stage as direct_stage,encode_input,STEPS
from vibeweights.reachability_learning_evaluation import generate,audit,SEEDS,SPLITS
from vibeweights.reachability_baselines import relabel,score
from vibeweights.reachability_protocol import closure_oracle,encode

def require(ok,why):
    if not ok:raise ContractError(why)
def train(root):
    root.mkdir(parents=True,exist_ok=False)
    examples=teacher_examples();pins={}
    for seed in FIT_SEEDS:
        for mode in MODES:
            name=f"{mode}-{seed}";pins[name]=stage(root/name,id=name,seed=seed,mode=mode,examples=examples)
    pins["clone"]=stage(root/"clone",id="clone",seed=FIT_SEEDS[0],mode="trained",examples=examples)
    pins["direct"]=direct_stage(root/"direct",id="direct")
    _write(root/"pins.json",pins);_write(root/"teacher.json",examples)
    print(json.dumps({"phase":"TRAINED","pins":pins,"teacher_sha256":_hash(examples)},indent=2))

def evaluate(root):
    # No teacher file or call. No fitting in this process.
    tick=time.perf_counter();pins=json.loads((root/"pins.json").read_text())
    require(set(pins)=={"direct","clone",*(f"{mode}-{seed}" for seed in FIT_SEEDS for mode in MODES)},"learned pins")
    cores={name:LearnedReachability(root/name,expected_sha256=sha) for name,sha in pins.items() if name!="direct"}
    cores["direct"]=ReachabilityWeights(root/"direct",expected_sha256=pins["direct"])
    base=f"trained-{FIT_SEEDS[0]}"
    require(cores[base].m["weights_sha256"]==cores["clone"].m["weights_sha256"],"learned exact rebuild")
    require(all(v.data_ptr()!=cores["clone"].t[k].data_ptr() for k,v in cores[base].t.items()),"learned private material")
    data=generate();protocol=audit(data);rows=data["rows"]
    p=[r["payload"] for r in rows];q=[relabel(r["payload"],seed=r["seed"],graph_id=r["pair_id"]) for r in rows]
    require(all(closure_oracle(v)==r["expected"] for v,r in zip(q,rows)),"relabel oracle invariance")
    x=torch.stack([encode_input(v) for v in p]);z=torch.stack([encode_input(v) for v in q])
    def predict(core,values,steps):
        return [v for i in range(0,len(values),128) for v in core.predict(values[i:i+128],steps=steps)]
    results={};predictions={};reports={}
    for name,core,steps in [(k,v,STEPS) for k,v in cores.items()]+[("one_step",cores[base],1)]:
        a=predict(core,x,steps);b=predict(core,z,steps)
        predictions[name]={"original":a,"relabel":b};results[name]={}
        for seed in SEEDS:
            results[name][str(seed)]={}
            for sp in SPLITS:
                idx=[i for i,r in enumerate(rows) if r["seed"]==seed and r["split"]==sp]
                results[name][str(seed)][sp]=score([rows[i] for i in idx],[a[i] for i in idx],[b[i] for i in idx],pair_key="pair_id")
        if name!="direct":
            reports[name]=core.m["recipe"]["fit"]
    expected=[r["expected"] for r in rows]
    target={"original":expected,"relabel":expected}
    require(predictions["direct"]==target,"DIRECT reference")
    # Scientific result is explicit, never manufactured by discarding seeds.
    trained=[f"trained-{seed}" for seed in FIT_SEEDS]
    fit_gate=all(v["true_correct"]==v["examples"] and v["true_minimum_margin"]>.5 and 0<v["closure_calls"]<=MAX_EVAL for name in trained for v in reports[name].values())
    exact_gate=all(predictions[name]==target for name in trained)
    control_gate=all(predictions[f"{mode}-{seed}"]!=target for seed in FIT_SEEDS for mode in ("initial","shuffled"))
    require(predictions["clone"]==predictions[base],"trained exact rebuild output")
    chain=encode_input(encode(12,[(i,i+1) for i in range(11)],0,11)).unsqueeze(0)
    chain_gate=all(cores[name].predict(chain,steps=10)==[0] and cores[name].predict(chain)==[1] for name in trained)
    recurrence_gate=predictions["one_step"]["original"]==[0]*len(rows)
    for core in cores.values():core.assert_live()
    aggregate={name:{sp:{k:sum(v[str(seed)][sp][k] for seed in SEEDS) for k in v[str(SEEDS[0])][sp]}
        for sp in SPLITS} for name,v in results.items()}
    report={"status":"COMPLETED","contract":"trained-local-rule-experiment-v1","protocol":protocol,
        "learned_reference_pass":fit_gate and exact_gate and control_gate and chain_gate and recurrence_gate,
        "gates":{"fit":fit_gate,"all_three_exact":exact_gate,"controls":control_gate,"max_path":chain_gate,"recurrence":recurrence_gate},
        "teacher_examples":17,"graph_training_examples":0,"trainable_shared_coefficients":5,
        "pins":pins,"fit_reports":reports,"results":results,"aggregate":aggregate,
        "prediction_sha256":_hash(predictions),"exact_clone_rebuild":True,"separate_process_teacher_free":not (root/"teacher.json").exists(),
        "workload":cores[base].workload(batch=1),"elapsed_seconds":time.perf_counter()-tick,
        "scope":"trained local rules under supplied graph-specific topology; not autonomous discovery, arbitrary graph size, or population integration"}
    require(report["separate_process_teacher_free"],"teacher file must be absent")
    _write(root/"fixtures.json",data);_write(root/"predictions.json",predictions);_write(root/"report.json",report)
    print(json.dumps({k:v for k,v in report.items() if k not in ("results","fit_reports")},indent=2))
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--phase",choices=("train","evaluate"),required=True)
    a=parser.parse_args();torch.set_num_threads(2)
    if a.phase=="train":train(a.output.resolve())
    else:evaluate(a.output.resolve())
if __name__=="__main__":main()
