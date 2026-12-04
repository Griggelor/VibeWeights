"""Matched generic mean pooling vs legacy sum pooling, teacher-free evaluation."""
import argparse
import json
from pathlib import Path
import torch

from vibeweights.fixture_memo import fixture_cache
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.majority_pooling_experiment import SEEDS_DATA,HELD_PLAN,HISTORY_COUNT,histories,split,require
from vibeweights.graph_acquired_competence import stage,AcquiredGraph,SEEDS,MODES,POOLINGS,BYTES
from vibeweights.reachability_learned_gates import stage as parent_stage,LearnedReachability,teacher_examples
from probe_graph_acquired_competence import fixtures as acquired,historical_structures
from probe_graph_majority_curriculum import encode_rows,evaluate_arm
from probe_graph_serial_peers import fixtures as peer_fixtures

CONTRACT="graph-majority-matched-pooling-v1"


def excluded_history():
    with fixture_cache():
        seen=set(historical_structures())
        old,prior=acquired();require(len(seen)==prior==3114,"legacy history")
        old_set={r["structure"] for r in old};seen.update(old_set)
        serial,prior=acquired(seed=160101,exclude_structures=old_set,pairs_per_split=8,packed=True)
        require(prior==3306 and len(serial)==64,"serial history")
        seen.update(r["structure"] for r in serial)
        earlier=draw_rows(seen);require(len(earlier)==224,"curriculum history")
        seen.update(r["structure"] for r in earlier)
        peer,prior=peer_fixtures();require(prior==len(seen)==3594,"peer history")
        seen.update(r["structure"] for r in peer)
    require(len(seen)==3618,"social history base")
    # Reserve the already preregistered dev163 corpus even though its CI is
    # still pending. No dependency on that candidate's scientific result.
    social=draw_rows(seen,(("holdout",8,4),("holdout",10,8),("structure_ood",9,4)),seed=163101)
    require(len(social)==32,"social history")
    seen.update(r["structure"] for r in social)
    require(len(seen)==HISTORY_COUNT,"pooling history total")
    return seen


def train(root):
    root.mkdir(parents=True,exist_ok=False);(root/"teacher").mkdir()
    excluded=excluded_history();data=histories(excluded)
    _write(root/"teacher"/"exclusions.json",sorted(excluded))
    _write(root/"teacher"/"fixtures.json",data)
    parent_pin=parent_stage(root/"parent",id="parent",seed=144001,mode="trained",examples=teacher_examples())
    parent=LearnedReachability(root/"parent",expected_sha256=parent_pin)
    pins={};teachers={};held={}
    for hist,rows in data.items():
        tr,te=split(rows);held[hist]=te
        evidence={"rows":tr};teachers[hist]=_hash(evidence)
        _write(root/"teacher"/(hist+".json"),evidence)
        x=encode_rows(tr);y=[r["expected"] for r in tr]
        for pooling in POOLINGS:
            for seed in SEEDS:
                for mode in MODES:
                    name=f"{hist}-{pooling}-{mode}-{seed}"
                    pins[name]=stage(root/name,parent,id=name,seed=seed,mode=mode,teacher_x=x,
                        teacher_y=y,teacher_sha256=teachers[hist],pooling=pooling)
        print(f"staged {hist}: same 48 labels for all three pooling arms",flush=True)
    parent.assert_live()
    _write(root/"held.json",held)
    _write(root/"stage.json",{"contract":CONTRACT,"pins":pins,"teachers":teachers,
        "parent_sha256":parent_pin,"excluded_count":len(excluded),"excluded_sha256":_hash(sorted(excluded)),
        "fixtures_sha256":_hash(data),"held_sha256":_hash(held)})


def evaluate(root):
    require(not (root/"teacher").exists() and not (root/"parent").exists(),"pooling teacher and parent absent")
    staged=json.loads((root/"stage.json").read_text());held=json.loads((root/"held.json").read_text())
    require(staged["contract"]==CONTRACT and staged["excluded_count"]==HISTORY_COUNT and
        _hash(held)==staged["held_sha256"] and set(held)=={str(s) for s in SEEDS_DATA},"pooling stage pins")
    names={f"{h}-{p}-{m}-{s}" for h in held for p in POOLINGS for m in MODES for s in SEEDS}
    require(set(staged["pins"])==names and set(staged["teachers"])==set(held),"pooling all models")
    seen=set()
    for rows in held.values():
        audit_rows(rows,seen,HELD_PLAN);seen.update(r["structure"] for r in rows)
    results={};predictions={};gates={}
    for hist,rows in held.items():
        for pooling in POOLINGS:
            for seed in SEEDS:
                for mode in MODES:
                    name=f"{hist}-{pooling}-{mode}-{seed}"
                    c=AcquiredGraph(root/name,expected_sha256=staged["pins"][name])
                    require(c.pooling==pooling and c.m["teacher_sha256"]==staged["teachers"][hist]
                        and c.m["parent_sha256"]==staged["parent_sha256"] and c.m["weight_bytes"]==BYTES,
                        "pooling matched artifact identity")
                    results[name],predictions[name]=evaluate_arm(root,name,staged["pins"][name],rows,int(hist))
    for hist in held:
        for seed in SEEDS:
            def at(p,m):return results[f"{hist}-{p}-{m}-{seed}"]
            for pooling in POOLINGS:
                t=at(pooling,"trained");i=at(pooling,"initial");w=at(pooling,"shuffled");base=at(POOLINGS[0],"trained")
                correct=t["majority"]["correct"]
                gates[f"{hist}-{pooling}-{seed}"]={"new_exact":correct==t["majority"]["relabel_correct"]==144,
                    "old_exact":t["old_retention"]==144,"above_initial":correct>i["majority"]["correct"],
                    "above_wrong_teacher":correct>w["majority"]["correct"],"recurrence_needed":t["one_step_correct"]<144,
                    "above_fixed_sum":correct>base["majority"]["correct"]}
    def passes(p,superiority=False):
        return all(all(v for k,v in g.items() if superiority or k!="above_fixed_sum")
            for name,g in gates.items() if f"-{p}-" in name)
    report={"status":"COMPLETED","contract":CONTRACT,"historical_exclusions":HISTORY_COUNT,"new_graphs":384,
        "histories":2,"teacher_per_history":48,"held_per_history":144,"teacher_and_parent_files_absent":True,
        "dataset_sha256":_hash(held),"prediction_sha256":_hash(predictions),"results":results,"gates":gates,
        "primary_pass":passes("active-mean-v1",True),
        "acquisition_pass_by_pooling":{p:passes(p) for p in POOLINGS},
        "scope":"generic supplied pooling prior; three stored coefficients per arm, mean-only has two effective degrees of freedom; no extrapolation beyond N=12 or autonomous admission"}
    _write(root/"predictions.json",predictions);_write(root/"report.json",report);print(json.dumps(report,indent=2))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--phase",choices=("train","evaluate"),required=True)
    parser.add_argument("--output",type=Path,required=True);a=parser.parse_args();torch.set_num_threads(2)
    (train if a.phase=="train" else evaluate)(a.output.resolve())


if __name__=="__main__":main()
