"""Compare two actual externally pinned dev219 arms; no post-hoc tuning."""
import argparse,json
from pathlib import Path
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_six_plasticity import MUTABLE
from probe_graph_serial_six_plasticity_cohort import read_plan
from probe_graph_serial_persistent_revision import load
from probe_graph_serial_selection_readback import require
from probe_graph_serial_six_plasticity import PREVIOUS_CHECKPOINT

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("second","prior","cohort","plastic","frozen","output"):p.add_argument("--"+n,type=Path,required=True)
    p.add_argument("--fresh-pin",required=True);a=p.parse_args()
    data,pins=read_plan(a.cohort,a.second,a.prior)
    require(pins["data_sha256"]==a.fresh_pin,"six paired exact cohort")
    reports={};records={}
    for mode in ("plastic","frozen"):
        root=getattr(a,mode);r=load(root,"report.json");rs=load(root,"records.json")
        require(r["contract"]=="six-persistent-plasticity-arm-v1" and r["status"]=="COMPLETED"
                and r["measurement_pass"] and all(r["technical"].values()) and r["mode"]==mode
                and r["prior_checkpoint_sha256"]==PREVIOUS_CHECKPOINT and r["cohort_sha256"]==a.fresh_pin
                and r["grant_sha256"]==_hash(r["grant"]) and r["records_sha256"]==_hash(rs)
                and r["actual_native_episodes"]==208 and r["actual_head_updates"]==sum(len(x["updates"]) for phase in rs for x in rs[phase]),
                "six paired actual complete arm")
        for phase in ("practice","held"):
            require(len(rs[phase])==len(data[phase])==104,"six paired exact phase")
            for i,(x,y) in enumerate(zip(rs[phase],data[phase])):
                require(x["episode"]==f"dev219-{phase}-{i}" and all(x[k]==y[k] for k in ("family","structure","expected"))
                        and x["correct"]==(x["released"]==([y["expected"]] if y["expected"] is not None else None))
                        and all(u["owner"] in MUTABLE for u in x["updates"])
                        and (mode=="plastic" and phase=="practice" or not x["updates"]),"six paired exact actual records")
        reports[mode]=r;records[mode]=rs
    g,h=(reports[m]["grant"] for m in ("plastic","frozen"))
    require([{**x,"learn":False} for x in g["schedule"]]==h["schedule"] and
            all(g[k]==h[k] for k in ("prior_checkpoint_sha256","prior_grant_sha256","baseline_guard","heads_sha256","owners","budget","verifier_sha256")),
            "six paired exact matched experiment")
    result={};science={}
    for mode in ("plastic","frozen"):
        held=records[mode]["held"];summary={}
        for family in ("21","22","23","24","opaque"):
            rows=[r for r in held if r["family"]==family];count={"21":16,"22":16,"23":16,"24":48,"opaque":8}[family]
            summary[family]={"cases":len(rows),"correct":sum(r["correct"] for r in rows),
                             "native_forwards":sum(r["actual"]["native_forwards"] for r in rows)}
            science[mode+"_"+family+"_correct"]=len(rows)==count and all(r["correct"] for r in rows)
            owner={"23":"learned","24":"learned-second"}.get(family)
            if owner:science[mode+"_"+family+"_causal"]=all(r["members"]==r["self_activated"]==[owner]
                       and r["independent"].get(owner) and r["causal"].get(owner)==1. for r in rows)
            elif family=="opaque":science[mode+"_opaque_zero_native"]=all(not r["members"] and r["actual"]["native_forwards"]==0 for r in rows)
            else:science[mode+"_"+family+"_no_new"]=all(not(set(r["members"])&set(MUTABLE)) for r in rows)
        result[mode]=summary
    aa,bb=(records[m]["held"] for m in ("plastic","frozen"))
    paired={"both_correct":sum(x["correct"] and y["correct"] for x,y in zip(aa,bb)),
            "plastic_only":sum(x["correct"] and not y["correct"] for x,y in zip(aa,bb)),
            "frozen_only":sum(not x["correct"] and y["correct"] for x,y in zip(aa,bb)),
            "both_wrong":sum(not x["correct"] and not y["correct"] for x,y in zip(aa,bb))}
    science["no_frozen_only_correct"]=paired["frozen_only"]==0
    science["actual_both_acquired_owners_change"]=all(reports["plastic"]["changed_weights"][o] and reports["plastic"]["updates_by_owner"][o]>0 for o in MUTABLE)
    science["frozen_unchanged"]=reports["frozen"]["actual_head_updates"]==0 and not any(reports["frozen"]["changed_weights"].values())
    report={"contract":"six-persistent-plasticity-probe-v1","status":"COMPLETED","measurement_pass":True,
            "retention_pass":all(science.values()),"scientific":science,"held":result,"paired":paired,
            "cohort_sha256":a.fresh_pin,"prior_checkpoint_sha256":PREVIOUS_CHECKPOINT,"actual_native_episodes":416,
            "actual_head_updates":reports["plastic"]["actual_head_updates"],"updates_by_owner":reports["plastic"]["updates_by_owner"],
            "arms":{m:{"grant_sha256":r["grant_sha256"],"final_checkpoint":r["checkpoints"]["held"],"final_heads_sha256":r["final_heads_sha256"]} for m,r in reports.items()}}
    a.output.mkdir(parents=True,exist_ok=False);_write(a.output/"report.json",report);print(json.dumps(report,indent=2))
if __name__=="__main__":main()
