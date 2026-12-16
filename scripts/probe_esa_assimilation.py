"""Native source-withheld reconstruction and recombination protocol.
Run only after both exact original source gates and cold receipts pass.
No held adaptation, no training, no production admission.
"""
import argparse
from pathlib import Path
import numpy as np
import torch
from safetensors.numpy import save_file,load_file
from vibeweights.esa_public_cohort import TASKS,PARENT,manifest,pin
from vibeweights.esa_assimilation_cohort import ARMS,LIMIT,fresh,assess_fresh,score
from vibeweights.esa_material_plan import build_plan
from vibeweights.esa_assimilation_plan import verify_plan,arm_factors
from vibeweights.esa_rounding import audit,digest
from vibeweights.dialogue_learning import require
from audit_esa_native_sources import read_original
from probe_esa_native_source import setup,source,bits,evaluate_rows,license_copy,dump,read,sha
from probe_native_bootstrap_comparison import model_hash,tensor_hash
from probe_scoped_causal_learning import generate

CONTRACT="esa1d-native-assimilation-v1"

def originals(a):
    return {t:read_original(t,getattr(a,t),getattr(a,t+"_sha256")) for t in TASKS}

def prepare(a):
    a.output.mkdir(parents=True,exist_ok=False)
    results=originals(a);records={t:x[0] for t,x in results.items()}
    if not all(r["qualified"] for r in records.values()):
        dump(a.output/"refusal.json",dict(status="SOURCE_BLOCKED",records=records,admission=False));return
    require(results[TASKS[0]][2]["source"]==results[TASKS[1]][2]["source"],"exact same native source receipt")
    plan,arrays=build_plan(records,{t:x[1] for t,x in results.items()})
    dump(a.output/"plan.json",plan);save_file(arrays,str(a.output/"snapshots.safetensors"))
    dump(a.output/"fresh.json",fresh())
    dump(a.output/"receipt.json",dict(contract=CONTRACT,plan_sha256=sha(a.output/"plan.json"),
        array_file_sha256=sha(a.output/"snapshots.safetensors"),fresh_file_sha256=sha(a.output/"fresh.json"),
        original_records=records,arms=list(ARMS),admission=False))

def read_plan(a):
    require(a.receipt_sha256 and sha(a.output/"receipt.json")==a.receipt_sha256,"externally pinned prepared receipt")
    rec=read(a.output/"receipt.json")
    require(rec["contract"]==CONTRACT and rec["arms"]==list(ARMS)
            and sha(a.output/"plan.json")==rec["plan_sha256"]
            and sha(a.output/"snapshots.safetensors")==rec["array_file_sha256"]
            and sha(a.output/"fresh.json")==rec["fresh_file_sha256"]
            and read(a.output/"fresh.json")==fresh(),"exact prepared material and fresh cohort")
    results=originals(a);records={t:x[0] for t,x in results.items()}
    require(records==rec["original_records"] and all(r["qualified"] for r in records.values()),"exact qualified original sources")
    require(results[TASKS[0]][2]["source"]==results[TASKS[1]][2]["source"],"exact same native source receipt")
    plan=read(a.output/"plan.json");arrays=load_file(str(a.output/"snapshots.safetensors"))
    verify_plan(plan,arrays,records)
    return rec,results,plan,arrays

def evaluate_fresh(m,t,info):
    rows=[]
    for q in fresh():
        ans=generate(m,t,info,q["prompt"],limit=LIMIT)
        rows.append(dict(id=q["id"],answer=ans,assessment=assess_fresh(q,ans)))
    return rows

def native_arm(a):
    rec,results,plan,arrays=read_plan(a)
    m,t,info,name,module=source(expected=results[TASKS[0]][2]["source"])
    base=module.weight.detach().clone()
    require(all(x[0]["parent_material_sha256"]==digest(bits(base)) for x in results.values()),
            "actual pinned native parent projection")
    f=arm_factors(a.arm,arrays)
    r=dict(contract=CONTRACT,arm=a.arm,source=info,projection=name,plan_sha256=plan["sha256"],
           prepared_receipt_sha256=a.receipt_sha256,original_records=rec["original_records"],
           fresh_cohort_sha256=pin(fresh()),training_steps=0,source_models_resident=0,admission=False)
    old={}
    if f is None:
        for task in TASKS:
            rows=evaluate_rows(m,t,info,manifest(task)["payload"]["held"])
            require(rows==results[task][2]["arms"]["parent"],"original native parent held replay")
            old[task]=rows
        r.update(status="COMPLETED",state_sha256=PARENT,rows=evaluate_fresh(m,t,info),
                 original_parent_replay=old)
    else:
        left,right=(torch.from_numpy(np.ascontiguousarray(x)).contiguous() for x in f)
        w=(base.float()+left@right.T).to(base.dtype).contiguous()
        r["rounding_audit"]=audit(bits(base),left.numpy(),right.numpy(),bits(w))
        r["factor_tensor_sha256"]={"left":tensor_hash(left),"right":tensor_hash(right)}
        r["child_tensor_sha256"]=tensor_hash(w)
        change=r["rounding_audit"]["actual_relative_parent_change"]
        # Same fixed cap as source fits; no per-arm shrink or held adjustment.
        if change is None or not 0<change<=.03:
            r.update(status="CAP_REFUSED",actual_relative_parent_change=change)
        else:
            try:
                with torch.no_grad():module.weight.copy_(w)
                state=model_hash(m);r["state_sha256"]=state
                if a.arm.startswith("independent-"):
                    task=a.arm.split("-")[1];source_rec,_,original=results[task]
                    require(tensor_hash(w)==source_rec["native_child_tensor_sha256"]
                            and state==source_rec["native_child_state_sha256"],"exact original source child from factors")
                    rows=evaluate_rows(m,t,info,manifest(task)["payload"]["held"])
                    require(rows==original["arms"]["child"],"exact original source child held replay")
                    r["original_source_replay"]=rows
                r["rows"]=evaluate_fresh(m,t,info)
                require(model_hash(m)==state,"frozen native candidate")
                r["status"]="COMPLETED"
            finally:
                with torch.no_grad():module.weight.copy_(base)
    require(model_hash(m)==PARENT,"exact restored parent after native arm")
    if r["status"]=="COMPLETED":r["fresh_scores"]=score(r["rows"])
    r["source_unchanged"]=True
    return r

def run(a,cold=False):
    require(a.arm in ARMS,"explicit predeclared native arm")
    path=a.output/"arms"/a.arm
    if not cold:path.mkdir(parents=True,exist_ok=False)
    r=native_arm(a)
    if cold:
        require(r==read(path/"report.json"),"exact independent native cold arm replay")
        dump(path/"cold.json",dict(status="COLD_EXACT",report_sha256=sha(path/"report.json"),
                                  arm=a.arm,admission=False))
    else:
        license_copy(path,r["source"]);dump(path/"report.json",r)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--phase",choices=("prepare","run","cold"),required=True)
    for task in TASKS:
        p.add_argument("--"+task,type=Path,required=True);p.add_argument("--"+task+"-sha256",required=True)
    p.add_argument("--output",type=Path,required=True);p.add_argument("--arm",choices=ARMS)
    p.add_argument("--receipt-sha256");a=p.parse_args();setup()
    if a.phase=="prepare":prepare(a)
    else:run(a,a.phase=="cold")
