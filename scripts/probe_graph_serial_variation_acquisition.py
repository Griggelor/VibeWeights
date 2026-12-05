"""Three-process experiment: prepare disjoint cohorts, fit, teacher-off score."""
import argparse,json,shutil
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.native_material_registry import _path
from vibeweights.serial_variation_acquisition import stage_acquisition,AcquiredVariation,TAG
from vibeweights.serial_variation_qualification import _truth
from vibeweights.majority_curriculum import draw_rows,audit_rows,label
from vibeweights.reachability_protocol import decode,structural_signature
from vibeweights.social_serial_context import native_payload
from vibeweights.serial_local_variation import _context
from vibeweights.looped_wsp import LoopedParityCore,pinned_file
from vibeweights.serial_archive_restore import archived_descriptor
from vibeweights.factory import digest
from vibeweights.graph_wsp_stitch import Stitch
from probe_graph_qualified_reactivation import fixtures as previous_fixtures
from probe_graph_serial_selection_readback import SOURCE_DATA,SOURCE_RECORDS,DATA,RECORDS,dbpin,require
from probe_graph_serial_archive import PRIOR
from probe_graph_serial_archive_restore import ARCHIVE_DATA,ARCHIVE_RECORDS
from probe_graph_serial_reactivation_utility import RESTORE_DATA,RESTORE_RECORDS
from probe_graph_serial_productive_reactivation import UTILITY_DATA,UTILITY_RECORDS
from probe_graph_serial_reactivation_restore import ACTIVE_DATA,ACTIVE_RECORDS,AUTH
from probe_graph_serial_local_variation import DATA as REACTIVATED_DATA,RECORDS as REACTIVATED_RECORDS,PINS

QUAL_DATA="ca76279ae688df4ec6dc75b756bcb7dfc32e810a1681fc089275ee04044edcd8"
QUAL_RECORDS="1d150a274ead839e2202433e272ab6824dd7ed3ae024734b590208f5fa6e6436"
TEACHER_LAYOUT=(("practice",8,8),("practice",9,8),("practice",10,8))
HELD_LAYOUT=(("holdout",8,4),("holdout",9,4),("holdout",11,4),("structure_ood",9,4))
SOURCES=("clone","mutation")
MODES=("initial","shuffled","trained")
SEED=159001
CAP=99232


def load(root,name):return json.loads((root/name).read_text())


# Match the actual LoopedParityCore runtime dependency set; the published
# reference program weights/run.py is not executed and was not in dev186's
# immutable native material archive.
WSP_RUNTIME_FILES=("weights/networks/parity.json","weights/networks/parity.npz","LICENSE")


def copy_receiver_material(material,target,row,copied):
    archived_descriptor(material,row)
    for name in WSP_RUNTIME_FILES:pinned_file(_path(material,row["root"]),name)
    for rel in [row["root"]+"/"+n for n in WSP_RUNTIME_FILES]+[row["bridge_root"]+"/"+n for n in ("manifest.json","weights.safetensors")]:
        src=_path(material,rel);dst=target/rel
        if rel not in copied:
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src,dst);copied.add(rel)
        require(digest(src)==digest(dst),"acquisition receiver copy pin")
    archived_descriptor(target.resolve(),row)


def prepare(a):
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False)
    teacher_dir=root/"teacher";held_dir=root/"held";teacher_dir.mkdir();held_dir.mkdir()
    prior_data,prior=previous_fixtures(return_seen=True)
    require(_hash(prior_data)==PRIOR and len(prior)==6954,"acquisition historical exclusion")
    seen=set(prior);learning=a.source/"serial-new-owner";material=(a.source/"serial-admission").resolve()
    old=load(learning,"fixtures.json");require(_hash(old)==SOURCE_DATA and _hash(load(learning,"records.json"))==SOURCE_RECORDS,"acquisition learning pin")
    for row in [x for rows in old.values() for x in rows if x["graph"] is not None]:
        sig=row["graph"]["structure"];require(sig not in seen,"acquisition historical duplicate");seen.add(sig)
    for folder,dp,rp in ((a.selection,DATA,RECORDS),(a.archive,ARCHIVE_DATA,ARCHIVE_RECORDS),
        (a.restored,RESTORE_DATA,RESTORE_RECORDS),(a.reactivation,UTILITY_DATA,UTILITY_RECORDS),
        (a.activated,ACTIVE_DATA,ACTIVE_RECORDS),(a.reactivated,REACTIVATED_DATA,REACTIVATED_RECORDS),
        (a.qualification,QUAL_DATA,QUAL_RECORDS)):
        data=load(folder,"fixtures.json");require(_hash(data)==dp and _hash(load(folder,"records.json"))==rp,"acquisition prior cohort pin")
        for r in data:
            if r["payload"][0]!=98:
                sig=structural_signature(*decode(r["payload"][1:])[:2]);require(sig not in seen,"acquisition prior overlap");seen.add(sig)
    require(len(seen)==7434,"acquisition exact prior count")
    q=load(a.qualification,"report.json");v=load(a.variation,"report.json")
    require(q["measurement_pass"] and q["mutation_retention_pass"] and q["records_sha256"]==QUAL_RECORDS and v["variation_pass"],
        "acquisition qualified experimental source")
    rows=draw_rows(seen,TEACHER_LAYOUT,seed=196101,max_payload=126);audit_rows(rows,seen,TEACHER_LAYOUT)
    teacher=[{"payload":r["payload"],"expected":r["expected"]} for r in rows];ts={r["structure"] for r in rows}
    require(len(teacher)==48 and len(ts)==48 and sum(r["expected"] for r in teacher)==24,"acquisition teacher budget")
    held=draw_rows(seen|ts,HELD_LAYOUT,seed=196102,max_payload=126);audit_rows(held,seen|ts,HELD_LAYOUT)
    require(len(held)==32,"acquisition held count")
    plans={};receivers={};copied=set()
    for session,owners in PINS.items():
        for owner,pin in owners.items():
            key=f"{session}-archive-{owner}";folder=a.variation/key
            plan=load(folder,"plan.json");staged=v["results"][key];qr=q["results"][key]
            pins={k:x["manifest_sha256"] for k,x in staged["report"]["material"].items()}
            require(plan["checkpoint"]==pin and plan["authorization_sha256"]==AUTH[key]
                and _hash(plan)==staged["plan_sha256"]==qr["plan_sha256"] and qr["candidate_pins"]==pins
                and qr["checkpoint"]==pin and qr["mutation_retains_all_families"] and not qr["admitted"],
                "acquisition exact candidate proof")
            plans[key]={"session":session,"checkpoint":pin,"plan_sha256":_hash(plan),"candidate_pins":pins}
            host=Cooperation(a.reactivated/f"{key}.sqlite")
            try:
                _,_,_,materials=_context(host,session,pin,AUTH[key])
            finally:host.close()
            receivers[key]=[r for r in materials if r["kind"]=="receiver"]
            for r in receivers[key]:
                copy_receiver_material(material,held_dir/"receiver-material",r,copied)
    common={"prior":7434,"teacher_sha256":_hash(teacher),"teacher_structures":sorted(ts),
        "held_sha256":_hash(held),"plans":plans,"qualification_records_sha256":QUAL_RECORDS}
    _write(teacher_dir/"inputs.json",common);_write(teacher_dir/"teacher.json",teacher);_write(teacher_dir/"excluded.json",sorted(seen))
    _write(held_dir/"inputs.json",common);_write(held_dir/"held.json",held);_write(held_dir/"receivers.json",receivers)
    print(json.dumps({"contract":"serial-acquisition-cohorts-v1","teacher":48,"held":32,**common},indent=2))


def train(a):
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False)
    common=load(a.teacher,"inputs.json");teacher=load(a.teacher,"teacher.json");excluded=load(a.teacher,"excluded.json")
    require(common["qualification_records_sha256"]==QUAL_RECORDS and common["prior"]==len(set(excluded))==7434
        and _hash(teacher)==common["teacher_sha256"] and sorted(structural_signature(*decode(r["payload"])[:2]) for r in teacher)==common["teacher_structures"]
        and not set(common["teacher_structures"])&set(excluded),"acquisition train exact disjoint input")
    material=(a.source/"serial-admission").resolve();results={}
    for key,info in common["plans"].items():
        host=Cooperation(a.reactivated/f"{key}.sqlite");folder=a.variation/key
        try:
            before=dbpin(host);plan=load(folder,"plan.json");require(_hash(plan)==info["plan_sha256"],"acquisition training plan pin")
            got={}
            for source in SOURCES:
                for mode in MODES:
                    dst=root/key/source/mode
                    pin=stage_acquisition(host,plan,material,folder,info["candidate_pins"][source],source,teacher,dst,
                        teacher_sha256=common["teacher_sha256"],excluded=excluded,seed=SEED,mode=mode,
                        source_weight_cap=692980,child_weight_cap=CAP)
                    m=load(dst,"manifest.json")["manifest"]
                    got[source+"-"+mode]={"sha256":pin,"fit":m["fit"],"inherited_sha256":m["inherited_sha256"],
                        "weights_sha256":m["weights_sha256"],"bytes":m["weight_bytes"]}
            require(dbpin(host)==before,"acquisition training source immutable")
            results[key]=got
        finally:host.close()
    out={"contract":"serial-variation-acquisition-training-v1","teacher_sha256":common["teacher_sha256"],
        "plans":common["plans"],"sources":4,"models":24,"results":results,"admitted":False}
    _write(root/"report.json",out);print(json.dumps(out,indent=2))


def evaluate(a):
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False)
    common=load(a.held,"inputs.json");held=load(a.held,"held.json");rows=load(a.held,"receivers.json")
    train_report=load(a.models,"report.json")
    require(train_report["contract"]=="serial-variation-acquisition-training-v1" and train_report["models"]==24
        and not train_report["admitted"] and train_report["plans"]==common["plans"]
        and train_report["teacher_sha256"]==common["teacher_sha256"] and _hash(held)==common["held_sha256"],
        "acquisition teacher-off pins")
    audit_rows(held,set(common["teacher_structures"]),HELD_LAYOUT)
    require(all(native_payload([TAG,*r["payload"]]) is None for r in held),"acquisition reference ABI gap")
    results={};records={};gates={};material=(a.held/"receiver-material").resolve()
    for key,info in common["plans"].items():
        receiver={}
        try:
            for r in rows[key]:
                w=LoopedParityCore(_path(material,r["root"]),device="cpu")
                require(w.provenance==r["receiver_provenance"] and w.required_weight_bytes+96==r["bytes"],"acquisition receiver material")
                b=Stitch(_path(material,r["bridge_root"]),expected_sha256=r["bridge_sha256"],receiver=w)
                receiver[r["id"]]=(w,b)
            per={};all_records={}
            for source in SOURCES:
                for mode in MODES:
                    arm=source+"-"+mode;t=train_report["results"][key][arm]
                    child=AcquiredVariation(a.models/key/source/mode,expected_sha256=t["sha256"],weight_budget_bytes=CAP)
                    m=child.m
                    require(m["teacher_sha256"]==common["teacher_sha256"] and m["candidate_sha256"]==info["candidate_pins"][source]
                        and m["plan_sha256"]==info["plan_sha256"] and m["source_mode"]==source and m["mode"]==mode
                        and m["seed"]==SEED and m["inherited_sha256"]==t["inherited_sha256"],"acquisition exact learned material")
                    recs=[];families={}
                    for row in held:
                        p=row["payload"];truth=_truth(p);expected,_=label(p)
                        require(expected==row["expected"],"acquisition independent held label")
                        pred=child.predict([TAG,*p]);state=child.state(p)[0,:len(truth)]
                        outputs={};old_correct=True
                        for k,(w,b) in receiver.items():
                            result=w.forward_embeddings(b.forward(state),cache_budget_bytes=w.cache_payload_bytes(len(truth)+1,len(truth)))
                            require(result["id"] in (0,1) and result["loops"]==len(truth),"acquisition actual old recurrence")
                            actual=result["id"];want=(sum(truth) if b.m["mode"]=="paired" else len(truth)-sum(truth))%2
                            outputs[k]={"actual":actual,"expected":want};old_correct &= actual==want
                        state_ok=state.tolist()==truth
                        family=f'{row["split"]}-{row["size"]}';f=families.setdefault(family,{"cases":0,"correct":0,"old_correct":0})
                        f["cases"]+=1;f["correct"]+=pred==expected;f["old_correct"]+=state_ok and old_correct
                        recs.append({"structure":row["structure"],"predicted":pred,"expected":expected,"state":state.tolist(),
                            "expected_state":truth,"old_outputs":outputs,"old_correct":state_ok and old_correct})
                    abstains=all(child.predict([98,196000+i]) is None for i in range(8))
                    child.assert_live()
                    per[arm]={"correct":sum(x["predicted"]==x["expected"] for x in recs),
                        "old_correct":sum(x["old_correct"] for x in recs),"families":families,"abstains":abstains,
                        "native_forwards":len(recs)*5,"inherited_sha256":m["inherited_sha256"],"weights_sha256":m["weights_sha256"]}
                    all_records[arm]=recs
                    del child
            cg={"all_abstain":all(v["abstains"] for v in per.values()),
                "retained_inherited":all(len({per[s+"-"+m]["inherited_sha256"] for m in MODES})==1 for s in SOURCES),
                "old_family_retention":all(v["old_correct"]==32 for v in per.values()),
                "trained_new_competence":all(per[s+"-trained"]["correct"]==32 for s in SOURCES),
                "trained_beats_controls":all(per[s+"-trained"]["correct"]>max(per[s+"-initial"]["correct"],per[s+"-shuffled"]["correct"]) for s in SOURCES)}
            results[key]=per;records[key]=all_records;gates[key]=cg
        finally:
            for w,b in receiver.values():b.t.clear();w.release_weights()
    out={"contract":"serial-variation-acquisition-probe-v1","status":"COMPLETED","sources":4,"models":24,"teacher_cases":48,
        "held_cases":32,"prior":7434,"teacher_sha256":common["teacher_sha256"],"held_sha256":common["held_sha256"],
        "records_sha256":_hash(records),"results":results,"gates":gates,"reference_abi_gap":True,
        "native_forwards":sum(v["native_forwards"] for p in results.values() for v in p.values()),
        "acquisition_pass":all(all(g.values()) for g in gates.values()),"admitted":False,
        "scope":"teacher-assisted isolated new task relative to serial ABI; no autonomous curriculum, no production admission, no genetic diversity claim"}
    _write(root/"records.json",records);_write(root/"report.json",out);print(json.dumps(out,indent=2))


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="phase",required=True)
    for phase,fields in (("prepare",("source","selection","archive","restored","reactivation","activated","reactivated","variation","qualification","output")),
        ("train",("source","reactivated","variation","teacher","output")),("evaluate",("held","models","output"))):
        q=sub.add_parser(phase)
        for n in fields:q.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();torch.set_num_threads(2);{"prepare":prepare,"train":train,"evaluate":evaluate}[a.phase](a)


if __name__=="__main__":main()
