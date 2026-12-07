"""Material-only dev229 replication, deliberately separate from full runtime CI.

Run stage and qualify as separate processes. Qualification has no parent
archive argument; stage reads teacher.json only. No population admission.
"""
import argparse,hashlib,json,zipfile,inspect
from pathlib import Path
from collections import defaultdict
import torch,safetensors
from safetensors.torch import load
from vibeweights import serial_temporal_readout as readout,serial_graph_latent_trace as trace
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.factory import digest
from vibeweights.serial_variation_acquisition import _pin
from vibeweights.serial_shortest_skill import teacher,checker
from vibeweights.social_serial import require

CONTRACT="dev229-local-full-horizon-readout-input-v1"

def git_blob(module):
    b=Path(inspect.getfile(module)).read_bytes()
    return hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()

def inputs(path,cohort):
    m=json.loads(path.read_text())
    require(m["contract"]==CONTRACT and m["admission_authorized"] is False
            and m["readout_blob"]==git_blob(readout) and m["trace_blob"]==git_blob(trace)
            and m["seeds"]==list(readout.SEEDS) and m["modes"]==list(readout.MODES)
            and m["fit_steps"]==readout.STEPS_FIT and digest(cohort)==m["cohort_zip_sha256"]
            and str(torch.__version__)=="2.10.0+cpu" and safetensors.__version__=="0.7.0",
            "local exact preregistered material experiment")
    return m

def fit_stage(m,source,cohort,out):
    require(digest(source)==m["source_zip_sha256"],"local exact source archive")
    with zipfile.ZipFile(source) as z:
        raw=json.loads(z.read("serial-admission/graph/manifest.json"))
        data=z.read("serial-admission/graph/weights.safetensors")
    mat=raw["manifest"];kind=mat["contract"];t=load(data)
    require(_hash(mat)==raw["sha256"] and mat["id"]==m["source_owner"]=="g"
            and mat["recipe"]["torch_version"]==str(torch.__version__)
            and hashlib.sha256(data).hexdigest()==mat["weights_sha256"]
            and len(data)==mat["file_bytes"] and _pin(t)==m["recurrence_sha256"],
            "local exact original material")
    counts=[]
    for c in range(3,9):
        core=_hash({"contract":"graph-native-multiport-v1","material_sha256":raw["sha256"],
                    "kind":kind,"count":c,"tag":13,"device":"cpu"})
        if _hash(["social-context-graph-v1","g",core,[21,22]])==m["source_sha256"]:counts.append(c)
    require(counts==[3],"local exact original owner identity")
    with zipfile.ZipFile(cohort) as z:rows=json.loads(z.read("teacher.json"))
    require(_hash(rows)==m["teacher_sha256"] and all(teacher(r["payload"])==r["expected"]
            and checker(r["payload"],r["expected"]) for r in rows),"local exact teacher labels")
    out.mkdir(parents=True,exist_ok=False)
    seal=readout.stage(t,kind,rows,out/"candidates",source_pin=m["source_sha256"],
                        teacher_pin=m["teacher_sha256"],authority_pin=_hash([CONTRACT,m]))
    require(_pin(t)==m["recurrence_sha256"],"local source unchanged")
    _write(out/"seal.json",seal)
    report={"contract":"dev229-local-material-only-stage-v1","status":"COMPLETED",
            "manifest_sha256":_hash(m),"seal_sha256":_hash(seal),"source_unchanged":True,
            "source_manifest_sha256":raw["sha256"],"source_owner_sha256":m["source_sha256"],
            "teacher_sha256":m["teacher_sha256"],"held_used":False,"diagnostic_used_for_fit":False,
            "full_application_readback":False,"selected":seal["selected"],"candidate_count":len(seal["candidates"]),
            "torch_version":str(torch.__version__)}
    _write(out/"report.json",report)
    return report

def qualify(m,staged,cohort,out):
    report=json.loads((staged/"report.json").read_text());seal=json.loads((staged/"seal.json").read_text())
    require(report["contract"]=="dev229-local-material-only-stage-v1" and report["status"]=="COMPLETED"
            and report["manifest_sha256"]==_hash(m) and report["source_unchanged"]
            and report["held_used"] is False and report["diagnostic_used_for_fit"] is False
            and report["seal_sha256"]==_hash(seal) and report["selected"]==seal["selected"]
            and seal["source_sha256"]==m["source_sha256"] and seal["recurrence_sha256"]==m["recurrence_sha256"]
            and seal["teacher_sha256"]==m["teacher_sha256"] and seal["authority_sha256"]==_hash([CONTRACT,m]),
            "local exact sealed stage")
    cs=seal["candidates"];selected=seal["selected"]
    require(set(cs)=={f"{s}-{mode}" for s in readout.SEEDS for mode in readout.MODES}
            and selected==min((k for k in cs if cs[k]["mode"]=="trained"),
            key=lambda k:(-cs[k]["fit"]["teacher_correct"],cs[k]["fit"]["teacher_loss"],k)),
            "local teacher-only selection")
    with zipfile.ZipFile(cohort) as z:rows=json.loads(z.read("held.json"))
    require(_hash(rows)==m["held_sha256"] and len(rows)==56
            and all(teacher(r["payload"])==r["expected"] and checker(r["payload"],r["expected"]) for r in rows),
            "local exact independent held labels")
    raw=[r["payload"][1:] for r in rows];results={}
    for name in sorted(cs):
        c=cs[name];child=readout.TemporalCandidate(staged/"candidates"/name,expected_sha256=c["sha256"])
        require(child.m["source_sha256"]==seal["source_sha256"] and child.m["recurrence_sha256"]==seal["recurrence_sha256"]
                and child.m["teacher_sha256"]==seal["teacher_sha256"] and child.m["authority_sha256"]==seal["authority_sha256"]
                and child.m["mode"]==c["mode"] and child.m["seed"]==c["seed"] and child.m["fit"]==c["fit"],
                "local exact sealed child")
        native=child.evaluate_raw(raw);child.assert_live();pred=native["predictions"]
        require(len(pred)==56 and all(type(y) is int and y in (0,1) for y in pred),"local prediction coverage")
        pairs=defaultdict(list);controls=[];correct=[];dist=defaultdict(lambda:{"correct":0,"cases":0})
        for r,y in zip(rows,pred):
            ok=checker(r["payload"],y);correct.append(ok)
            if r["pair_id"] is None:controls.append(ok)
            else:pairs[r["pair_id"]].append(ok)
            k=str(r["distance"]);dist[k]["correct"]+=int(ok);dist[k]["cases"]+=1
        require(len(pairs)==24 and all(len(p)==2 for p in pairs.values()) and len(controls)==8,
                "local exact paired controls")
        results[name]={"correct":sum(correct),"cases":56,"both_correct_pairs":sum(all(p) for p in pairs.values()),
                       "unreachable_correct":sum(controls),"by_case":correct,"predictions":pred,"scores":native["scores"],
                       "native_batch_forwards":native["native_batch_forwards"],"teacher_correct":c["fit"]["teacher_correct"],
                       "mode":c["mode"],"seed":c["seed"],"distance_breakdown":dict(dist)}
        child.t.clear()
    s=results[selected];seed=s["seed"];controls={mode:results[f"{seed}-{mode}"] for mode in ("initial","reversed","terminal")}
    scientific={"selected_teacher_exact":s["teacher_correct"]==48,
                "selected_held_exact":s["correct"]==56,
                "selected_all_matched_pairs":s["both_correct_pairs"]==24,
                "selected_unreachable_exact":s["unreachable_correct"]==8,
                "beats_same_seed_controls":all(s["correct"]>v["correct"] for v in controls.values()),
                "terminal_control_no_pair_solution":all(v["both_correct_pairs"]==0 for v in results.values() if v["mode"]=="terminal")}
    require(set(scientific)==set(m["scientific_gates"]),"local exact unchanged scientific gates")
    positive=all(scientific.values());out.mkdir(parents=True,exist_ok=False)
    result={"contract":"dev229-local-material-only-qualification-v1","status":"COMPLETED","measurement_pass":True,
            "scientific_qualification_pass":positive,"scientific":scientific,"selected":selected,
            "selected_sha256":cs[selected]["sha256"],"manifest_sha256":_hash(m),"seal_sha256":_hash(seal),
            "teacher_sha256":m["teacher_sha256"],"held_sha256":m["held_sha256"],"results":results,
            "native_batch_forwards":sum(v["native_batch_forwards"] for v in results.values()),
            "parent_material_accessed":False,"training_in_qualification":False,"full_application_readback":False,
            "admission_authorized":False,"disposition":"LOCAL_QUALIFICATION_POSITIVE" if positive else "REJECT_GENERALIZATION_OR_CONTROL"}
    _write(out/"report.json",result);return result

def main():
    p=argparse.ArgumentParser(description=__doc__);subs=p.add_subparsers(dest="action",required=True)
    for action in ("stage","qualify"):
        sub=subs.add_parser(action)
        for key in ("manifest","cohort","output","source" if action=="stage" else "staged"):
            sub.add_argument("--"+key,type=Path,required=True)
    a=p.parse_args();torch.set_num_threads(2);m=inputs(a.manifest,a.cohort)
    r=fit_stage(m,a.source,a.cohort,a.output) if a.action=="stage" else qualify(m,a.staged,a.cohort,a.output)
    print(json.dumps({k:v for k,v in r.items() if k!="results"},indent=2))

if __name__=="__main__":main()
