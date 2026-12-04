"""Two additive learning cycles, retained material and fresh teacher-free evaluation."""
import argparse
import json
from pathlib import Path
import torch

from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.reachability_baselines import relabel,score
from vibeweights.majority_curriculum import audit_rows,breakdown
from vibeweights.majority_pooling_experiment import histories as first_histories,split as first_split,HELD_PLAN as RETENTION_PLAN
from vibeweights.continual_graph_experiment import histories,PRIOR,SEEDS_DATA,HELD_PLAN,audit_second,require
from vibeweights.reachability_learned_gates import stage as base_stage,LearnedReachability,teacher_examples
from vibeweights.graph_acquired_competence import stage as first_stage,AcquiredGraph,SEEDS,MODES
from vibeweights.graph_continual_competence import stage,ContinualGraph,POOLING,WEIGHT_BYTES,retained_sha
from probe_graph_majority_pooling import excluded_history
from probe_graph_majority_curriculum import encode_rows

CONTRACT="graph-continual-two-cycle-evidence-v1"
FIRST_HELD="66371ada93911b9f52a1587de4dcbea34e6007d1a82f44d2d9e865ac716a3d48"


def train(root):
    root.mkdir(parents=True,exist_ok=False);(root/"teacher").mkdir();(root/"parents").mkdir()
    excluded=excluded_history();first=first_histories(excluded)
    require(_hash({h:first_split(rows)[1] for h,rows in first.items()})==FIRST_HELD,"dev164 held pin")
    for rows in first.values():excluded.update(r["structure"] for r in rows)
    require(len(excluded)==PRIOR,"continual prior")
    data=histories(excluded)
    _write(root/"teacher"/"first.json",first)
    _write(root/"teacher"/"second.json",data)
    _write(root/"teacher"/"excluded.json",sorted(excluded))
    bp=base_stage(root/"parents"/"base",id="base",seed=144001,mode="trained",examples=teacher_examples())
    base=LearnedReachability(root/"parents"/"base",expected_sha256=bp)
    pins={};parents={};teachers={};held={}
    for h,(old_hist,first_rows) in zip(data,first.items()):
        tr,old_held=first_split(first_rows);rows=data[h];teacher=rows["teacher"]
        old_sha=_hash({"rows":tr});new_sha=_hash({"rows":teacher})
        teachers[h]={"first":old_sha,"second":new_sha}
        held[h]={"new":rows["held"],"retention":rows["retention"]}
        x=encode_rows(tr);y=[r["expected"] for r in tr]
        x2=encode_rows(teacher);y2=[r["expected"] for r in teacher]
        for seed in SEEDS:
            name=f"{h}-{seed}";p=root/"parents"/name
            # Reconstruct the actual dev164 trained first-generation recipe.
            pp=first_stage(p,base,id=f"{old_hist}-{POOLING}-trained-{seed}",seed=seed,mode="trained",
                teacher_x=x,teacher_y=y,teacher_sha256=old_sha,pooling=POOLING)
            parent=AcquiredGraph(p,expected_sha256=pp)
            # Verify first-generation original held and newly independent
            # retention material before learning; never train on either.
            for cohort in (old_held,rows["retention"]):
                v=encode_rows(cohort)
                require(parent.predict(v,task="majority")==[r["expected"] for r in cohort] and
                    parent.predict(v)==[r["reachability"] for r in cohort],"continual first generation qualification")
            parents[name]={"sha256":pp,"weights_sha256":parent.m["weights_sha256"],
                "retained_sha256":retained_sha(parent.t),"first_teacher_sha256":old_sha}
            for mode in MODES:
                child=f"{h}-{mode}-{seed}"
                pins[child]=stage(root/child,parent,id=child,seed=seed,mode=mode,
                    teacher_x=x2,teacher_y=y2,teacher_sha256=new_sha)
        print(f"staged two-cycle history {h}: 48 + 48 labels",flush=True)
    base.assert_live()
    _write(root/"held.json",held)
    _write(root/"stage.json",{"contract":CONTRACT,"ancestor_sha256":bp,"parents":parents,"teachers":teachers,
        "pins":pins,"prior":PRIOR,"exclusions_sha256":_hash(sorted(excluded)),"held_sha256":_hash(held)})


def encoded_pair(rows,hist):
    return encode_rows(rows),torch.stack([encode_rows([{"payload":relabel(r["payload"],seed=int(hist),graph_id=r["pair_id"])}])[0]
        for r in rows])


def evaluate(root):
    require(not (root/"parents").exists() and not (root/"teacher").exists(),"continual no parent or teacher material")
    staged=json.loads((root/"stage.json").read_text());held=json.loads((root/"held.json").read_text())
    require(staged["contract"]==CONTRACT and staged["prior"]==PRIOR and _hash(held)==staged["held_sha256"]
        and set(held)=={str(s) for s in SEEDS_DATA},"continual stage identity")
    require(set(staged["pins"])=={f"{h}-{m}-{s}" for h in held for m in MODES for s in SEEDS} and
        set(staged["parents"])=={f"{h}-{s}" for h in held for s in SEEDS},"continual all arms")
    seen=set();results={};predictions={};gates={}
    for hist,cohorts in held.items():
        rows=cohorts["new"];old=cohorts["retention"]
        audit_second(rows,seen,HELD_PLAN);seen.update(r["structure"] for r in rows)
        audit_rows(old,seen,RETENTION_PLAN);seen.update(r["structure"] for r in old)
        x,q=encoded_pair(rows,hist);ox,oq=encoded_pair(old,hist)
        for seed in SEEDS:
            parent=staged["parents"][f"{hist}-{seed}"]
            for mode in MODES:
                name=f"{hist}-{mode}-{seed}";c=ContinualGraph(root/name,expected_sha256=staged["pins"][name]);c.assert_live()
                m=c.m
                require(m["seed"]==seed and m["mode"]==mode and m["parent_sha256"]==parent["sha256"] and
                    m["parent_weights_sha256"]==parent["weights_sha256"] and m["retained_sha256"]==parent["retained_sha256"] and
                    m["first_teacher_sha256"]==parent["first_teacher_sha256"]==staged["teachers"][hist]["first"] and
                    m["teacher_sha256"]==staged["teachers"][hist]["second"] and m["ancestor_sha256"]==staged["ancestor_sha256"],
                    "continual ancestry")
                p=c.predict(x,task="second");rel=c.predict(q,task="second");short=c.predict(x,task="second",steps=1)
                first=c.predict(ox,task="majority");first_rel=c.predict(oq,task="majority")
                new_first=c.predict(x,task="majority");new_first_rel=c.predict(q,task="majority")
                reach=[c.predict(v) for v in (x,q,ox,oq)]
                require(first==first_rel==[r["expected"] for r in old] and
                    new_first==new_first_rel==[r["majority"] for r in rows] and
                    reach==[[r["reachability"] for r in cohort] for cohort in (rows,rows,old,old)],
                    "continual retained competence")
                results[name]={"second":score(rows,p,rel,pair_key="pair_id"),"by":breakdown(rows,p,rel),
                    "first_retained":len(old),"first_retained_new_cases":len(rows),"reachability_retained":len(rows)+len(old),
                    "one_step_correct":sum(a==r["expected"] for a,r in zip(short,rows)),
                    "weight_bytes":WEIGHT_BYTES,"retained_sha256":m["retained_sha256"],
                    "new_coefficients":{k:v.tolist() for k,v in c.t.items() if k.startswith("second.")}}
                predictions[name]={"second":p,"relabel":rel,"one_step":short,"first":first,"first_relabel":first_rel,
                    "first_new":new_first,"first_new_relabel":new_first_rel,"reachability":reach}
                c.assert_live()
            t=results[f"{hist}-trained-{seed}"];i=results[f"{hist}-initial-{seed}"];w=results[f"{hist}-shuffled-{seed}"]
            correct=t["second"]["correct"]
            gates[f"{hist}-{seed}"]={"second_exact":correct==t["second"]["relabel_correct"]==144,
                "first_exact":t["first_retained"]==t["first_retained_new_cases"]==144,
                "reachability_exact":t["reachability_retained"]==288,"above_initial":correct>i["second"]["correct"],
                "above_wrong_teacher":correct>w["second"]["correct"],"recurrence_needed":t["one_step_correct"]<144}
    report={"status":"COMPLETED","contract":CONTRACT,"prior":PRIOR,"new_graphs":672,"histories":2,
        "first_teacher_per_history":48,"second_teacher_per_history":48,"held_second":144,"held_first":144,
        "parent_and_teacher_files_absent":True,"dataset_sha256":_hash(held),"prediction_sha256":_hash(predictions),
        "results":results,"gates":gates,"two_cycle_pass":all(all(g.values()) for g in gates.values()),
        "scope":"two sequential additive learned readouts on one supplied frozen graph representation; no self-selected architecture or autonomous lifecycle"}
    _write(root/"predictions.json",predictions);_write(root/"report.json",report);print(json.dumps(report,indent=2))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--phase",choices=("train","evaluate"),required=True)
    parser.add_argument("--output",type=Path,required=True);a=parser.parse_args();torch.set_num_threads(2)
    (train if a.phase=="train" else evaluate)(a.output.resolve())


if __name__=="__main__":main()
