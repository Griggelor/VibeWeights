"""Cold qualification of sealed dev227 candidates, no parent material.

All held outcomes retained, including negative generalization. This process
does not fit, select, adjust thresholds or use the teacher rows.
"""
import argparse,json
from collections import defaultdict
from pathlib import Path
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_temporal_readout import TemporalCandidate,SEEDS,MODES
from vibeweights.serial_shortest_skill import teacher,checker
from probe_graph_serial_persistent_revision import load
from probe_graph_serial_selection_readback import require

CONTRACT="actual-temporal-readout-qualification-v1"

def score_rows(rows,pred):
    require(len(rows)==len(pred)==56 and all(type(y) is int and y in (0,1) for y in pred),
            "temporal qualification exact predictions")
    pairs=defaultdict(list);controls=[];correct=[]
    for r,y in zip(rows,pred):
        ok=checker(r["payload"],y);correct.append(ok)
        if r["pair_id"] is None:controls.append(ok)
        else:pairs[r["pair_id"]].append(ok)
    require(len(pairs)==24 and all(len(p)==2 for p in pairs.values()) and len(controls)==8,
            "temporal qualification exact paired controls")
    return {"correct":sum(correct),"cases":56,"both_correct_pairs":sum(all(p) for p in pairs.values()),
            "unreachable_correct":sum(controls),"by_case":correct}

def qualification(staged,held_root):
    root=Path(__file__).resolve().parents[1]/"evidence"
    manifest=load(root,"dev227-measurement-inputs.json")
    report=load(staged,"report.json");seal=load(staged,"seal.json")
    require(report["contract"]=="actual-temporal-readout-staging-v1" and report["staging_pass"]
            and report["source_unchanged"] and report["cold_released"]
            and report["seal_sha256"]==_hash(seal) and report["selected"]==seal["selected"]
            and report["teacher_sha256"]==seal["teacher_sha256"]==manifest["teacher_sha256"]
            and report["held_sha256"]==manifest["held_sha256"]
            and seal["source_sha256"]==manifest["source_sha256"] and seal["recurrence_sha256"]==manifest["recurrence_sha256"]
            and report["held_used"] is False and seal["held_used"] is False
            and report["diagnostic_used_for_fit"] is False,"temporal qualification exact sealed stage")
    candidates=seal["candidates"]
    require(set(candidates)=={f"{s}-{m}" for s in SEEDS for m in MODES}
            and seal["selected"]==min((k for k in candidates if candidates[k]["mode"]=="trained"),
                key=lambda k:(-candidates[k]["fit"]["teacher_correct"],candidates[k]["fit"]["teacher_loss"],k)),
            "temporal qualification teacher-only preselected candidate")
    rows=load(held_root,"held.json")
    require(_hash(rows)==manifest["held_sha256"] and len(rows)==56
            and all(teacher(r["payload"])==r["expected"] and checker(r["payload"],r["expected"]) for r in rows),
            "temporal qualification independently verified held labels")
    raw=[r["payload"][1:] for r in rows];results={}
    for name in sorted(candidates):
        c=candidates[name];child=TemporalCandidate(staged/"candidates"/name,expected_sha256=c["sha256"])
        require(child.m["source_sha256"]==seal["source_sha256"] and child.m["recurrence_sha256"]==seal["recurrence_sha256"]
                and child.m["teacher_sha256"]==seal["teacher_sha256"] and child.m["authority_sha256"]==seal["authority_sha256"]
                and child.m["mode"]==c["mode"] and child.m["seed"]==c["seed"] and child.m["fit"]==c["fit"],
                "temporal qualification exact cold sealed material")
        out=child.evaluate_raw(raw);child.assert_live()
        stats=score_rows(rows,out["predictions"])
        results[name]={**stats,"predictions":out["predictions"],"scores":out["scores"],
                       "native_batch_forwards":out["native_batch_forwards"],
                       "teacher_correct":c["fit"]["teacher_correct"],"mode":c["mode"],"seed":c["seed"]}
        child.t.clear()
    selected=seal["selected"];s=results[selected];seed=s["seed"]
    controls={m:results[f"{seed}-{m}"] for m in ("initial","reversed","terminal")}
    scientific={"selected_teacher_exact":s["teacher_correct"]==48,
                "selected_held_exact":s["correct"]==56,
                "selected_all_matched_pairs":s["both_correct_pairs"]==24,
                "selected_unreachable_exact":s["unreachable_correct"]==8,
                "beats_same_seed_controls":all(s["correct"]>v["correct"] for v in controls.values()),
                "terminal_control_no_pair_solution":all(v["both_correct_pairs"]==0 for v in results.values() if v["mode"]=="terminal")}
    positive=all(scientific.values())
    result={"contract":CONTRACT,"status":"COMPLETED","measurement_pass":True,
            "qualification_pass":positive,"scientific":scientific,"selected":selected,
            "selected_sha256":candidates[selected]["sha256"],"seal_sha256":_hash(seal),
            "teacher_sha256":seal["teacher_sha256"],"held_sha256":manifest["held_sha256"],
            "results":results,"native_batch_forwards":sum(v["native_batch_forwards"] for v in results.values()),
            "parent_material_accessed":False,"training_in_qualification":False,
            "new_skill_claimed":positive,"admission_authorized":False,
            "disposition":"QUALIFIED_EXPERIMENTAL" if positive else "REJECT_GENERALIZATION_OR_CONTROL"}
    return result

def main():
    p=argparse.ArgumentParser()
    for n in ("staged","held","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();result=qualification(a.staged,a.held)
    a.output.mkdir(parents=True,exist_ok=False);_write(a.output/"report.json",result)
    print(json.dumps(result,indent=2))

if __name__=="__main__":main()
