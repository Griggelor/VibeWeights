"""Matched fresh majority curricula and independent legacy diagnosis."""
import argparse
import json
from pathlib import Path
from time import perf_counter

import torch

from vibeweights.fixture_memo import fixture_cache
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.majority_curriculum import (SEED,PLAN,HELD,require,draw_rows,split_rows,audit_rows,breakdown)
from vibeweights.reachability_baselines import relabel,score
from vibeweights.reachability_weights import encode_input
from vibeweights.reachability_learned_gates import stage as parent_stage,LearnedReachability,teacher_examples
from vibeweights.graph_acquired_competence import stage,AcquiredGraph,SEEDS,MODES
from probe_graph_acquired_competence import fixtures as acquired,historical_structures

CONTRACT="graph-majority-size-curriculum-v1"
LEGACY_TEACHER="6859b67a81c0e6fed17c5530f1fb2065cf1bf9bb826fbf0dbf4546b011497f24"
LEGACY_HELD="5d06a0b66010bd6fac3c59739a2a79a9d92fda9710593e48122d5040198241d7"


def encode_rows(rows):
    return torch.stack([encode_input(r["payload"]) for r in rows])


def train(root):
    root.mkdir(parents=True,exist_ok=False)
    start=perf_counter()
    with fixture_cache():
        history=set(historical_structures())
        old,prior=acquired()
        require(prior==len(history)==3114,"dev159 exclusion count")
        old_teacher=[r for r in old if r["split"]=="practice"]
        old_held=[r for r in old if r["split"]!="practice"]
        require(_hash({"rows":old_teacher})==LEGACY_TEACHER and _hash(old_held)==LEGACY_HELD,"dev159 data pins")
        seen={r["structure"] for r in old}
        serial,serial_prior=acquired(seed=160101,exclude_structures=seen,pairs_per_split=8,packed=True)
        require(serial_prior==3306 and len(serial)==64,"dev160 exclusion count")
        excluded=history|seen|{r["structure"] for r in serial}
        require(len(excluded)==3370,"curriculum historical union")
    rows=draw_rows(excluded)
    arms,held=split_rows(rows)
    require(len(rows)==224,"curriculum unique graph count")
    print(f"fresh fixtures {len(rows)}, historical exclusions {len(excluded)}, {perf_counter()-start:.3f}s",flush=True)
    (root/"teacher").mkdir()
    _write(root/"held.json",held)
    _write(root/"legacy-held.json",old_held)
    _write(root/"teacher"/"exclusions.json",sorted(excluded))
    _write(root/"teacher"/"fixtures.json",rows)
    pin=parent_stage(root/"parent",id="parent",seed=144001,mode="trained",examples=teacher_examples())
    parent=LearnedReachability(root/"parent",expected_sha256=pin)
    pins={};teachers={}
    for arm,teacher in {**arms,"legacy":old_teacher}.items():
        evidence={"rows":teacher}
        teachers[arm]=_hash(evidence)
        _write(root/"teacher"/(arm+".json"),evidence)
        x=encode_rows(teacher);y=[r["expected"] for r in teacher]
        modes=MODES if arm!="legacy" else ("trained",)
        seeds=SEEDS if arm!="legacy" else (SEEDS[0],)
        for seed in seeds:
            for mode in modes:
                name=f"{arm}-{mode}-{seed}"
                pins[name]=stage(root/name,parent,id=name,seed=seed,mode=mode,teacher_x=x,teacher_y=y,teacher_sha256=teachers[arm])
        print(f"staged {arm}: {len(teacher)} labels",flush=True)
    parent.assert_live()
    _write(root/"stage.json",{"contract":CONTRACT,"parent":pin,"pins":pins,"teachers":teachers,
        "excluded_count":len(excluded),"excluded_sha256":_hash(sorted(excluded)),"fixture_sha256":_hash(rows),
        "held_sha256":_hash(held),"legacy_held_sha256":_hash(old_held)})


def evaluate_arm(root,name,pin,rows,seed):
    c=AcquiredGraph(root/name,expected_sha256=pin)
    c.assert_live()
    x=encode_rows(rows)
    q=torch.stack([encode_input(relabel(r["payload"],seed=seed,graph_id=r["pair_id"])) for r in rows])
    pred=c.predict(x,task="majority");rel=c.predict(q,task="majority")
    old=c.predict(x);old_rel=c.predict(q)
    short=c.predict(x,task="majority",steps=1)
    reach=[r["reachability"] for r in rows]
    require(old==old_rel==reach,"curriculum old competence retention")
    result={"majority":score(rows,pred,rel,pair_key="pair_id"),"by":breakdown(rows,pred,rel),
        "old_retention":len(reach),"one_step_correct":sum(a==r["expected"] for a,r in zip(short,rows)),
        "weight_bytes":c.m["weight_bytes"],"learned_coefficients":{k:v.tolist() for k,v in c.t.items() if k.startswith("majority.")}}
    c.assert_live()
    return result,{"majority":pred,"relabel":rel,"old":old,"one_step":short}


def evaluate(root):
    require(not (root/"teacher").exists() and not (root/"parent").exists(),"teacher/parent absent from inference root")
    staged=json.loads((root/"stage.json").read_text())
    rows=json.loads((root/"held.json").read_text())
    old_rows=json.loads((root/"legacy-held.json").read_text())
    require(staged["contract"]==CONTRACT and staged["excluded_count"]==3370 and
        len(rows)==len(old_rows)==144 and _hash(rows)==staged["held_sha256"] and
        _hash(old_rows)==staged["legacy_held_sha256"]==LEGACY_HELD and staged["teachers"]["legacy"]==LEGACY_TEACHER,"curriculum stage pins")
    audit_rows(rows,(),tuple(p for p in PLAN if p[0] in HELD))
    require(len(staged["pins"])==19,"curriculum all arms")
    results={};predictions={}
    for name,pin in staged["pins"].items():
        legacy=name.startswith("legacy-")
        results[name],predictions[name]=evaluate_arm(root,name,pin,old_rows if legacy else rows,159101 if legacy else SEED)
    legacy=results[f"legacy-trained-{SEEDS[0]}"]
    require(legacy["majority"]["correct"]==legacy["majority"]["relabel_correct"]==120,"dev159 historical diagnosis reproduced")
    gates={}
    for seed in SEEDS:
        t=results[f"diverse-trained-{seed}"];n=results[f"narrow-trained-{seed}"]
        i=results[f"diverse-initial-{seed}"];w=results[f"diverse-shuffled-{seed}"]
        gates[str(seed)]={"new_exact":t["majority"]["correct"]==t["majority"]["relabel_correct"]==144,
            "old_exact":t["old_retention"]==144,"above_initial":t["majority"]["correct"]>i["majority"]["correct"],
            "above_wrong_teacher":t["majority"]["correct"]>w["majority"]["correct"],
            "recurrence_needed":t["one_step_correct"]<144,
            "above_narrow":t["majority"]["correct"]>n["majority"]["correct"]}
    report={"status":"COMPLETED","contract":CONTRACT,"teacher_cases_per_arm":48,"shared_teacher_cases":16,
        "new_graphs":224,"held_cases":144,"teacher_and_parent_files_absent":True,"excluded_count":3370,
        "dataset_sha256":_hash(rows),"prediction_sha256":_hash(predictions),"results":results,"gates":gates,
        "acquisition_pass":all(all(v for k,v in g.items() if k!="above_narrow") for g in gates.values()),
        "curriculum_pass":all(all(g.values()) for g in gates.values()),
        "scope":"supplied count feature topology; matched label budget, one fresh fixture history, three initialization seeds; no autonomous admission"}
    _write(root/"predictions.json",predictions);_write(root/"report.json",report)
    print(json.dumps(report,indent=2))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase",choices=("train","evaluate"),required=True)
    parser.add_argument("--output",type=Path,required=True)
    a=parser.parse_args();torch.set_num_threads(2)
    (train if a.phase=="train" else evaluate)(a.output.resolve())


if __name__=="__main__":
    main()
