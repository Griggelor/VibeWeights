"""Matched native assimilation: legacy vs migrated perceptual encoding."""
import argparse,json,shutil
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.native_material_registry import _path
from vibeweights.serial_variation_acquisition import AcquiredVariation,TAG
from vibeweights.serial_requested_acquisition import execute_request,POLICY,CONTRACT as EXECUTION
from probe_graph_serial_learning_requests import PINS as CURRENT_PINS,DATA as OPP_DATA,RECORDS as OPP_RECORDS,teach,check
from probe_graph_serial_selection_readback import refusal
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
BID_PINS={
"paired-redundant-archive-a":"b9257029cc98140216141a0f005aff8800bb2c28620abd5e6edf7fe48cf7ab62",
"paired-redundant-archive-b":"e576de73c2bd8cc0912e3f5e85a754844b35fb85c3763723b1326ee4c4dccd8a",
"swapped-redundant-archive-a":"29c398e643dd5499b16d3c458ebba089f38fc6c83d1ffd2206d52848e09284d2",
"swapped-redundant-archive-b":"126d6d387af6bd5cd61612c634701addd900ecae548b3c6225b73adce0968da0"}
PREVIOUS_TEACHER="31abb73c5547c9c28ec421562721c549fbbb343f9eb073f9bcf4c2cce7d62ae5"
PREVIOUS_HELD="32a1cd19bb3fcb9df460f60a7286cbe132fe7918e329dc37095293e72a584152"
PREVIOUS_RECORDS="4b2317df9b0369afa7051ef80b7aaad36e09f2d50ab2d0b909837d99dd948d2f"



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



from vibeweights.serial_assimilation import ARMS
from vibeweights.serial_inherited_assimilation import prepare_inherited_experiment,capture_snapshot,read_inheritance
from vibeweights.serial_perception_runtime import episode_impulse
from probe_graph_serial_perception_migration import PINS as MIGRATION_PINS
from vibeweights.managed_serial_application import IMPULSE
from probe_graph_serial_assimilation import preflight_full_group,check_actual_native,check_receipt,PER,FULL_CAP,PLANNED_NATIVE_LIMIT,ACTUAL_NATIVE_LIMIT
from vibeweights.social_serial import ASSIMILATION_POLICY,BUDGET,METRICS,verify_history,plan
from vibeweights.serial_workspace import read_receipt
from probe_graph_serial_selection_readback import oracle_for
from probe_graph_serial_opportunity import verifier
from collections import defaultdict
import random,math

SNAPSHOTS={
"paired-redundant-archive-a":"bada49a8b2da5e6ad91993bd6007cca996deb2528a11aa0b54447166d16732e2",
"paired-redundant-archive-b":"1d96ce4086277921703f641f110db0e7049384d001f77604aaae0c46586a4f5d",
"swapped-redundant-archive-a":"696b0b5df09097e6fa05cfe37f0c4e364037d5e7ce9bfa3ce7af432f36481ad8",
"swapped-redundant-archive-b":"8dea69099ab4ccae27167f621b47fdc77da22fb149448a373309f7578ba4235c"}
REQUEST_TEACHER="7df9cae3cca659f74cb092e2843b5697d113b1040d6809a0f714ebcfacbee4e1"
REQUEST_HELD="ba69bbce9d8b2a6a610ba968ad667fa09d2eef0f83f9889ec0c3aa3476abdc89"
REQUEST_RECORDS="dc6a6b3d76a46e53d4b6e3ed4ba10276ddf7d25bab82b89b19226d08897d62cb"
PRACTICE=(("practice",8,24),("practice",9,24),("practice",10,24))
FINAL=(("holdout",8,6),("holdout",9,6),("holdout",11,6),("structure_ood",9,6))
def transport(rows,seed):
    pairs=defaultdict(list);counts=defaultdict(int);data=[]
    for row in rows:pairs[(row["split"],row["size"],row["pair_id"])].append(row)
    for (sp,n,_),rs in pairs.items():
        tag=(21,22,23)[counts[sp,n]%3];counts[sp,n]+=1
        for r in rs:
            payload=[tag,*r["payload"]];expected=float(2*r["expected"]-1) if tag==23 else oracle_for(payload)[1]
            data.append({"payload":payload,"expected":expected,"family":str(tag),"structure":r["structure"]})
    random.Random(seed).shuffle(data)
    return data


def historical_exclusion(a):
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
    prev_t=load(a.previous_teacher,"teacher.json");prev_h=load(a.previous_held,"held.json");prev=load(a.previous_acquisition,"report.json")
    require(_hash(prev_t)==PREVIOUS_TEACHER and _hash(prev_h)==PREVIOUS_HELD
        and prev["acquisition_pass"] and prev["records_sha256"]==_hash(load(a.previous_acquisition,"records.json"))==PREVIOUS_RECORDS,
        "requested acquisition exact previous learning")
    for row in prev_t+prev_h:
        sig=structural_signature(*decode(row["payload"])[:2]);require(sig not in seen,"requested acquisition previous overlap");seen.add(sig)
    op=load(a.opportunities,"report.json");exposure=load(a.opportunities,"fixtures.json")
    lr=load(a.learning_requests,"report.json")
    require(len(seen)==7514 and op["opportunity_pass"] and _hash(exposure)==OPP_DATA
        and _hash(load(a.opportunities,"records.json"))==OPP_RECORDS and lr["learning_request_pass"]
        and lr["source_records_sha256"]==OPP_RECORDS and set(lr["results"])==set(BID_PINS),
        "requested acquisition actual learning bid sources")
    for row in exposure:
        if row["payload"][0] in (21,22,23):
            sig=structural_signature(*decode(row["payload"][1:])[:2]);require(sig not in seen,"requested acquisition exposure overlap");seen.add(sig)
    require(len(seen)==7546,"requested acquisition exact prior structures")

    teacher=load(a.request_teacher,"teacher.json");held=load(a.request_held,"held.json");evaluation=load(a.request_evidence,"report.json")
    require(_hash(teacher)==REQUEST_TEACHER and _hash(held)==REQUEST_HELD and evaluation["acquisition_pass"]
        and evaluation["records_sha256"]==_hash(load(a.request_evidence,"records.json"))==REQUEST_RECORDS,
        "assimilation actual requested acquisition evidence")
    for row in teacher+held:
        sig=structural_signature(*decode(row["payload"])[:2]);require(sig not in seen,"assimilation prior learning overlap");seen.add(sig)
    require(len(seen)==7626,"inherited assimilation prior count")
    prior_p=load(a.previous_assimilation,"practice.json");prior_h=load(a.previous_assimilation,"held.json")
    require(_hash(prior_p)=="f82a6121caf22081168626e89b836677bbd713b170e38757ce4521ae145de44c"
        and _hash(prior_h)=="9de70151a4051fa8d2f3fcb2c61b10f47f5e1f65d083dd3a94ffaa300e9eb4c5",
        "inherited assimilation exact excluded cold-start cohorts")
    for row in prior_p+prior_h:
        if row["structure"] is None:continue
        sig=structural_signature(*decode(row["payload"][1:])[:2])
        require(sig==row["structure"] and sig not in seen,"inherited assimilation prior graph overlap")
        seen.add(sig)
    require(len(seen)==7818,"inherited assimilation exact prior count")
    prior_p=load(a.previous_inherited,"practice.json");prior_h=load(a.previous_inherited,"held.json")
    require(_hash(prior_p)=="349bc92634a70636dd27b2706a79ac439ae9eed432f5ee7aa34baef32b87a90f"
        and _hash(prior_h)=="ad9cdbf75813e5e3a77bf2c0dc52171798ebd31b637a940adb1db4c4e3223a67",
        "perception runtime exact excluded inherited cohorts")
    for row in prior_p+prior_h:
        if row["structure"] is None:continue
        sig=structural_signature(*decode(row["payload"][1:])[:2])
        require(sig==row["structure"] and sig not in seen,"perception runtime prior overlap")
        seen.add(sig)
    require(len(seen)==8010,"perception runtime exact prior count")
    return seen,evaluation


def prepare(a):
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False)
    seen,evaluation=historical_exclusion(a)
    rows=draw_rows(seen,PRACTICE,seed=203101,max_payload=126);audit_rows(rows,seen,PRACTICE)
    practiced={r["structure"] for r in rows};held_rows=draw_rows(seen|practiced,FINAL,seed=203102,max_payload=126)
    audit_rows(held_rows,seen|practiced,FINAL)
    practice=transport(rows,203103);heldout=transport(held_rows,203104)
    practice.extend({"payload":[98,203000+i],"expected":None,"family":"opaque","structure":None} for i in range(8))
    heldout.extend({"payload":[98,203100+i],"expected":None,"family":"opaque","structure":None} for i in range(8))
    random.Random(203105).shuffle(practice);random.Random(203106).shuffle(heldout)
    require(len(practice)==152 and len(heldout)==56,"assimilation exact episode plan")
    _write(root/"practice.json",practice);_write(root/"held.json",heldout)
    _write(root/"pins.json",{"prior":8010,"source_snapshots":SNAPSHOTS,"practice_sha256":_hash(practice),"held_sha256":_hash(heldout),
        "evaluation_sha256":_hash(evaluation),"request_records_sha256":REQUEST_RECORDS})
    print("assimilation cohorts",_hash(practice),_hash(heldout),flush=True)


def measure(a):
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    practice=load(a.cohorts,"practice.json");held=load(a.cohorts,"held.json");pins=load(a.cohorts,"pins.json")
    evaluation=load(a.request_evidence,"report.json");train=load(a.models,"report.json")
    require(pins["prior"]==8010 and pins["source_snapshots"]==SNAPSHOTS
        and pins["practice_sha256"]==_hash(practice) and pins["held_sha256"]==_hash(held)
        and pins["evaluation_sha256"]==_hash(evaluation) and evaluation["records_sha256"]==REQUEST_RECORDS
        and evaluation["acquisition_pass"] and train["executions"]==evaluation["executions"],
        "assimilation exact cohort and acquisition pins")
    mreport=load(a.migration_evidence,"report.json")
    require(mreport["migration_plan_pass"] and mreport["readback_episodes"]==5824
        and not mreport["runtime_changed"] and not mreport["admission_authorized"]
        and {k:v["plan_sha256"] for k,v in mreport["results"].items()}==MIGRATION_PINS,
        "perception runtime actual migration evidence")
    migrated=a.mode=="migrated"
    material=(a.source/"serial-admission").resolve();results={};gates={};records={}
    for key in sorted(CURRENT_PINS):
        session=key.rsplit("-archive-",1)[0];checkpoint,_=CURRENT_PINS[key];request=evaluation["requests"][key]
        execution=load(a.models/key,"request-execution.json");require(_hash(execution)==evaluation["executions"][key],
            "assimilation exact executed local bid")
        source=Cooperation(a.opportunities/f"{key}.sqlite")
        try:
            srcpin=dbpin(source);per={};all_records={};technical={}
            snap=capture_snapshot(source,session,checkpoint,AUTH[key])
            require(_hash(snap)==SNAPSHOTS[key],"inherited assimilation independent snapshot pin")
            migration=load(a.migration_evidence,f"{key}-migration.json")
            require(_hash(migration)==MIGRATION_PINS[key],"perception runtime exact migration plan")
            for arm in ARMS:
                print("assimilation",key,arm,flush=True)
                host=Cooperation(root/f"{key}-{arm}.sqlite");app=None
                opts={"authorization_sha256":AUTH[key],"source_key":key,"session":"assimilation203",
                    "arm":arm,"evaluation":evaluation,"execution":execution,"request":request,
                    "evaluation_sha256":pins["evaluation_sha256"],"execution_sha256":evaluation["executions"][key],
                    "material_root":material,"child_root":None if arm=="none" else a.models/key/arm.split("-")[0]/arm.split("-")[1],
                    "weight_budget_bytes":FULL_CAP,"episode_budget":PER,"oracle_id":"assimilation203"}
                mopts={"migration":migration,"expected_migration_sha256":MIGRATION_PINS[key]} if migrated else {}
                def prepare_arm(**kw):return prepare_inherited_experiment(host,source,session,checkpoint,
                    **{"expected_snapshot_sha256":SNAPSHOTS[key],**opts,**mopts,**kw})
                try:
                    cap=692980 if arm=="none" else FULL_CAP
                    require(refusal(lambda:prepare_arm(weight_budget_bytes=cap-1),"full weight cap")
                        and refusal(lambda:prepare_arm(execution_sha256="0"*64),"successful acquisition evidence"),
                        "assimilation preflight refusal")
                    require(refusal(lambda:prepare_arm(expected_snapshot_sha256="0"*64),"snapshot identity"),
                        "inherited assimilation wrong snapshot refused")
                    if migrated:
                        require(refusal(lambda:prepare_arm(expected_migration_sha256="0"*64),"projection pin"),
                            "perception runtime wrong migration pin refused")
                    app=prepare_arm()
                    require(app.pop.spec["impulse_source_sha256"]==(migration["new_impulse_sha256"] if migrated else IMPULSE),
                        "perception runtime exact impulse ABI")
                    if migrated:
                        before_unknown=dbpin(host)
                        require(refusal(lambda:app.run("unknown",[76,203999],lambda v:(False,0.),practice=True),"unknown symbol")
                            and dbpin(host)==before_unknown,"perception runtime unknown input fail closed")
                        require(migration["registry"]["22"]!=migration["registry"]["23"],"perception runtime separated slots")
                    require(app.report["owned_weight_bytes"]==cap and not app.report["admitted"],
                        "assimilation actual preparation")
                    require(refusal(lambda:app.pop.run("assimilation203","unsafe",[1.]*32,[98,1],lambda v:(False,0.),
                        oracle_id="assimilation203",serial_budget=PER,learn=False,all_active=True),
                        "prepared experiment"),"assimilation raw execution refused")
                    # Independently compare every old head and every new edge before practice.
                    old=set(snap["owners"]);forkpin=app.report["head_inheritance"]["sha256"]
                    require(all(app.pop._head("assimilation203",r["owner"],r["peer"])[0].tolist()==r["weights"]
                        and app.pop._head("assimilation203",r["owner"],r["peer"])[1:]==(r["revision"],r["sha256"])
                        for r in snap["heads"]),"inherited assimilation exact old heads")
                    require(not host.db.execute("SELECT 1 FROM social_heads_v1 WHERE session=?",
                        ("assimilation203",)).fetchone(),"inherited assimilation no synthetic historical updates")
                    if arm!="none":
                        require(all(app.pop._head("assimilation203",o,q)[0].count_nonzero().item()==0
                            and app.pop._head("assimilation203",o,q)[1:]==(0,"")
                            for o,q in [("learned",p) for p in ["",*sorted(old)]]+
                                [(p,"learned") for p in sorted(old)]),"inherited assimilation neutral new owner")
                    persisted=read_inheritance(host,source,"assimilation203",expected_fork_sha256=forkpin)
                    require(persisted["snapshot"]==snap and persisted.get("migration")== (migration if migrated else None),
                        "inherited assimilation initial cold readback")
                    max_plan=preflight_full_group(app.pop,practice+held)
                    work=dict.fromkeys(METRICS,0);rec=[];max_actual=0
                    for i,row in enumerate(practice):
                        rr=app.run(f"practice-{i}",row["payload"],verifier(row),seed=203200+i,practice=True,shots=2)
                        require(rr["impulse"]==episode_impulse(app.pop,row["payload"]),"perception runtime actual practice impulse")
                        require(all(u["owner"]=="learned" for u in rr["updates"]),
                            "inherited assimilation only newcomer learning")
                        actual=rr["serial_causal"]["actual"];check_actual_native(actual)
                        max_actual=max(max_actual,actual["native_forwards"])
                        for k in METRICS:work[k]+=actual[k]
                    heads=host.db.execute("SELECT owner,peer,revision,sha FROM social_heads_v1 ORDER BY owner,peer,revision").fetchall()
                    headpin=_hash(heads);heldwork=dict.fromkeys(METRICS,0);families={}
                    for i,row in enumerate(held):
                        rr=app.run(f"held-{i}",row["payload"],verifier(row),seed=203500+i)
                        require(rr["impulse"]==episode_impulse(app.pop,row["payload"]),"perception runtime actual held impulse")
                        actual=check_receipt(host,app,rr,verifier(row));max_actual=max(max_actual,actual["native_forwards"])
                        for k in METRICS:heldwork[k]+=actual[k]
                        serial=rr["serial_causal"];f=families.setdefault(row["family"],{"cases":0,"correct":0,"abstentions":0,
                            "learned_natural":0,"learned_causal":0,"native_forwards":0,"owner_steps":0,"subsets":0,
                            "learned_membership":0,"original_membership":0})
                        f["cases"]+=1;f["correct"]+=rr["verified"] if row["expected"] is not None else rr["released"] is None
                        f["abstentions"]+=rr["released"] is None;f["native_forwards"]+=actual["native_forwards"]
                        f["learned_natural"]+="learned" in rr["self_activated"]
                        f["learned_membership"]+="learned" in rr["members"]
                        f["original_membership"]+=len(set(rr["members"])&old)
                        f["owner_steps"]+=actual["owner_steps"];f["subsets"]+=actual["subsets"]
                        f["learned_causal"]+=serial["participation_credit"].get("learned")==1.
                        require(not rr["shot_ids"] and not rr["updates"],"assimilation frozen natural evaluation")
                        rec.append({"episode":rr["episode"],"receipt_sha256":_hash({k:v for k,v in rr.items() if k!="historical"}),
                            "family":row["family"],"members":rr["members"],"self_activated":rr["self_activated"],
                            "released":rr["released"],"verified":rr["verified"],"actual":actual,
                            "learned_independent":serial["independent_competence"].get("learned",False),
                            "learned_causal":serial["participation_credit"].get("learned",0.)})
                    frozen=_hash(host.db.execute("SELECT owner,peer,revision,sha FROM social_heads_v1 ORDER BY owner,peer,revision").fetchall())==headpin
                    resumed=refusal(lambda:app.run("resume",[98,1],lambda v:(False,0.),practice=True),"cannot resume practice")
                    unchanged=all(app.pop._head("assimilation203",r["owner"],r["peer"])[0].tolist()==r["weights"]
                        and app.pop._head("assimilation203",r["owner"],r["peer"])[1:]==(r["revision"],r["sha256"])
                        for r in snap["heads"])
                    persisted=read_inheritance(host,source,"assimilation203",expected_fork_sha256=forkpin)
                    cold=persisted["snapshot"]==snap and persisted.get("migration")== (migration if migrated else None)
                    released=app.release()["resident_bytes"]==0
                    technical[arm]={"frozen":frozen,"resume_refused":resumed,"release":released,"source_immutable":dbpin(source)==srcpin,
                        "held_count":len(rec)==56,"inherited_heads_exact":unchanged,
                        "cold_source_readback":cold}
                    per[arm]={"families":families,"practice_work":work,"held_work":heldwork,"owned_weight_bytes":cap,
                        "head_sha256":headpin,"report":app.report,"max_full_group_plan":max_plan,
                        "max_actual_native_forwards":max_actual}
                    all_records[arm]=rec
                finally:
                    if app is not None:app.release()
                    host.close()
            baseline=per["none"]["families"]
            science={}
            for arm in ("clone-trained","mutation-trained"):
                observed=per[arm]["families"]
                controls=[per[arm.split("-")[0]+"-"+mode]["families"] for mode in ("initial","shuffled")]
                science[arm]={"old_retention":all(observed[k]["correct"]==baseline[k]["correct"]==16 for k in ("21","22")),
                    "novel_correct":observed["23"]["correct"]==16,
                    "beats_controls":observed["23"]["correct"]>max(baseline["23"]["correct"],*(x["23"]["correct"] for x in controls)),
                    "natural_and_causal":observed["23"]["learned_natural"]==observed["23"]["learned_causal"]==16,
                    "opaque_abstention":observed["opaque"]["correct"]==8}
                if migrated:
                    science[arm]["no_new_owner_on_old_or_opaque"]=all(observed[k]["learned_membership"]==0 for k in ("21","22","opaque"))
                    science[arm]["no_old_owner_on_new"]=observed["23"]["original_membership"]==0
            results[key]={"arms":per,"scientific":science};records[key]=all_records;gates[key]=technical
        finally:source.close()
    out={"status":"COMPLETED","contract":"serial-perception-runtime-probe-v1","prior":8010,"mode":a.mode,"sources":4,"arms":7,
        "practice_cases":152,"held_cases":56,"episodes":4*7*208,"practice_sha256":pins["practice_sha256"],
        "held_sha256":pins["held_sha256"],"records_sha256":_hash(records),"results":results,"technical":gates,
        "measurement_pass":all(all(all(g.values()) for g in arms.values()) for arms in gates.values()),
        "assimilation_pass":all(all(all(g.values()) for g in x["scientific"].values()) for x in results.values()),
        "admitted":False,"source_snapshots":SNAPSHOTS,"head_policy":"frozen-original-source-bases","migration_pins":MIGRATION_PINS,"planned_native_limit":PLANNED_NATIVE_LIMIT,"actual_native_limit":ACTUAL_NATIVE_LIMIT}
    _write(root/"records.json",records);_write(root/"report.json",out);print(json.dumps(out,indent=2))


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="phase",required=True)
    for phase,fields in (("prepare",("source","selection","archive","restored","reactivation","activated","reactivated","qualification",
        "previous_teacher","previous_held","previous_acquisition","opportunities","learning_requests","request_teacher","request_held","request_evidence","previous_assimilation","previous_inherited","output")),
        ("measure",("source","opportunities","request_evidence","models","cohorts","migration_evidence","output"))):
        q=sub.add_parser(phase)
        for n in fields:q.add_argument("--"+n,type=Path,required=True)
        if phase=="measure":q.add_argument("--mode",choices=("legacy","migrated"),required=True)
    a=p.parse_args();{"prepare":prepare,"measure":measure}[a.phase](a)


if __name__=="__main__":main()
