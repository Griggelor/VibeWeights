"""Actual two reusable successor segments, gated on positive dev219 evidence.
Repeated held diagnostics only, no fresh scientific result or new admission.
"""
import argparse,json
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_persistent_continuation import ContinuationApplication
from vibeweights.serial_persistent_learning import LearningApplication,schedule_for
from vibeweights.serial_persistent_perception_revision import PerceptionRevision
from vibeweights.serial_second_readout import SecondSkillCandidate,MAX_CHILD_BYTES
from vibeweights.serial_second_peer import qualified,SecondSkillPeer,NEW_OWNER
from vibeweights.serial_six_experiment import SixExperiment,SESSION
from vibeweights.serial_six_admission import SixAdmission
from vibeweights.serial_six_runtime import SixRuntime,grant_for,HEAD,JOURNAL
from vibeweights import social_revisions
from vibeweights.serial_persistent_runtime import _head_pin
from vibeweights.majority_curriculum import audit_rows
from probe_graph_serial_persistent_revision import PINS,COMPARISON,load
from probe_graph_serial_persistent_runtime import EVENTS
from probe_graph_serial_persistent_retention import read_cohorts
from probe_graph_serial_perception_runtime import CURRENT_PINS,AUTH,PER,FULL_CAP
from probe_graph_serial_selection_readback import dbpin,require,refusal
from probe_graph_serial_opportunity import verifier
from probe_graph_serial_persistent_plasticity import read_plan,schedule_rows
from probe_graph_serial_second_readout import cohorts,COHORT,FRESH,LEARNING,CHECKPOINT,INGRESS,REVISION,TEACHER,HELD,SECOND,EXCLUDED,LAYOUT
from probe_graph_serial_second_skill import exclusion
from probe_graph_serial_second_peer import SEAL,CHILD
from probe_graph_serial_six_cohort import audit as audit_six,CONTRACT as COHORT_CONTRACT

STAGING_PLAN="8c2dd023943b0486644b2c26c0dbbd8a86a3b6067de038f2d7fb239b555edcee"
QUALIFICATION="27d25bced959a1304ea651762d7ddbc2bc9e24d9fdfdc9c577d072b637a1b85f"
FAMILIES=("21","22","23","24","opaque")


ADMISSION="049fb96a8e2b1639c2d9120cf8cd2692bad6e02b3baeae5ffaed3c53949cc5a5"
ADMITTED_POP="593ab008612199f694f655d24a4c328035ebb73433cb525af02103284341b7ff"
ADMITTED_HEADS="e53eb7eab47c824745a6e96f5533ac08a8db7e1a3dbcf8c27186fc4394acaf19"


from vibeweights.serial_six_plasticity import SixPlasticity,plan_segment,MUTABLE,HEAD as PLASTIC_HEAD,JOURNAL as PLASTIC_JOURNAL,STEPS
from probe_graph_serial_six_plasticity_cohort import read_plan as read_fresh

PREVIOUS_GRANT="ea7980c93fd3d9483a4a3cebce58aeee78993f3274b3a98282ceee537002fa8b"
PREVIOUS_CHECKPOINT="a4b6b38d9eeaebc3ca5464f10d8d1a7a5268c4e6b7e0dcc3e44077b4d820165e"


from vibeweights.serial_six_continuation import SixContinuation,plan_continuation
def bind_episode_verifier(mapping, oracle, message):
    """Snapshot an episode lookup so later segment preparation cannot rebind it."""
    bound=dict(mapping)
    def score(ep,payload):
        require(ep in bound,message)
        row=bound[ep]
        require(payload==row["payload"],message)
        return oracle(row)
    return score

def main(*,readback=None):
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("source","opportunities","request_evidence","models","cohorts","migrated","comparison","revision",
              "prior","fresh","retention","continuation","continuation_summary","learning_summary","learned","plasticity","ingress",
              "perception","second","staged","qualification","six","mixed","assimilation","admitted","executed","new_cohort","plastic_arm","frozen_arm","paired","recomputed","output"):p.add_argument("--"+n,type=Path,required=True)
    for n in ("key","arm","continuation-pin","checkpoint-pin","expected-cohort-sha256"):p.add_argument("--"+n,required=True)
    p.add_argument('--expected-paired-sha256',required=True)
    p.add_argument('--fresh-pin',required=True)
    if readback is not None:
        p.add_argument('--actual-continuation',type=Path,required=True)
        p.add_argument('--actual-report-pin',required=True)
        p.add_argument('--shortest-cohort',type=Path,required=True)
        p.add_argument('--actual-ingress',type=Path)
        p.add_argument('--actual-revision',type=Path)
        p.add_argument('--baseline-cohort',type=Path)
        p.add_argument('--actual-baseline',type=Path)
        p.add_argument('--actual-temporal',type=Path)
        p.add_argument('--temporal-material-zip',type=Path)
        p.add_argument('--topology-evidence-zip',type=Path)
        p.add_argument('--seven-cohort-zip',type=Path)
        p.add_argument('--dev235-evidence-zip',type=Path)
        p.add_argument('--dev236-staging-zip',type=Path)
        p.add_argument('--seven-binding',type=Path)
        p.add_argument('--seven-binding-pin')
        p.add_argument('--seven-authority-pin')
        p.add_argument('--seven-admission-event-pin')
        p.add_argument('--seven-admitted',type=Path)
        p.add_argument('--seven-runtime-cohort',type=Path)
        p.add_argument('--seven-prior-runtime',type=Path)
        p.add_argument('--seven-successor-cohorts',type=Path)
    a=p.parse_args();a.mode='plastic';torch.set_num_threads(2)
    require((a.key,a.arm)==("paired-redundant-archive-a","clone-trained"),"six runtime canonical actual source")
    key,arm=a.key,a.arm;session=key.rsplit("-archive-",1)[0];checkpoint,_=CURRENT_PINS[key]
    fresh,pins=read_cohorts(a.prior)
    retention=load(a.retention,"report.json");prior_report=load(a.continuation,"report.json")
    require(retention["retention_pass"] and retention["new_native_episodes"]==896
            and retention["cohort_sha256"]==pins["cohorts_sha256"]==COHORT
            and prior_report["contract"]=="persistent-continuation-probe-arm-v1"
            and prior_report["source"]==key and prior_report["arm"]==arm and prior_report["continuation_pass"]
            and len(prior_report["gates"])==19 and all(prior_report["gates"].values())
            and prior_report["continuation_sha256"]==a.continuation_pin==_hash(prior_report["continuation"])
            and prior_report["final_checkpoint"]==a.checkpoint_pin
            and prior_report["boundary"]["new_episodes"]==114 and prior_report["prior_episodes"]==112
            and prior_report["continuation"]["prior_checkpoint_sha256"]==retention["results"][key][arm]["checkpoints"]["after"],
            "ingress exact actual dev208 proof")
    aggregate=load(a.continuation_summary,"report.json")
    require(aggregate["contract"]=="persistent-continuation-probe-v1" and aggregate["status"]=="COMPLETED"
            and aggregate["continuation_pass"] and aggregate["arms"]==8 and aggregate["gates_passed"]==152
            and aggregate["committed_native_episodes"]==16 and aggregate["aborted_native_attempts"]==8
            and aggregate["prior_replayed"]==896 and not aggregate["learning_authorized"]
            and len(aggregate["results"])==8 and len({(r["source"],r["arm"]) for r in aggregate["results"]})==8
            and all(r["continuation_pass"] and len(r["gates"])==19 and all(r["gates"].values()) for r in aggregate["results"])
            and [r for r in aggregate["results"] if (r["source"],r["arm"])==(key,arm)]==[prior_report],
            "ingress exact completed eight-arm continuation evidence")
    revision=load(a.revision,"report.json");source=revision["results"][key][arm]
    require(source["event_sha256"]==EVENTS[key][arm]==prior_report["boundary"]["event_sha256"]
            and source["plan_sha256"]==PINS[key][arm],"learning original event pin")
    comparison=load(a.comparison,"report.json")
    require(_hash(comparison)==COMPARISON,"learning original comparison pin")
    grant=prior_report["continuation"]["grant"]
    opts=dict(expected_event_sha256=source["event_sha256"],expected_plan_sha256=source["plan_sha256"],
              expected_grant_sha256=source["grant_sha256"],weight_budget_bytes=FULL_CAP,
              grant=grant,execution_grant_sha256=_hash(grant),oracle_id=grant["oracle_id"],verifier_sha256=grant["verifier_sha256"],
              authorization_sha256=AUTH[key],source_key=key,arm=arm,audit_session="assimilation203",
              comparison=comparison,comparison_sha256=COMPARISON,migrated=load(a.migrated,"report.json"),
              records=load(a.migrated,"records.json"),practice=load(a.cohorts,"practice.json"),held=load(a.cohorts,"held.json"),
              evaluation=load(a.request_evidence,"report.json"),execution=load(a.models/key,"request-execution.json"),
              material_root=(a.source/"serial-admission").resolve(),child_root=a.models/key/arm.split("-")[0]/"trained",
              episode_budget=PER,verifier=lambda row,value:verifier(row)(value),
              expected_continuation_sha256=a.continuation_pin,expected_checkpoint_sha256=a.checkpoint_pin)

    learning=load(a.learning_summary,"report.json")
    require(learning["contract"]=="persistent-online-learning-probe-v1" and learning["status"]=="COMPLETED"
            and learning["learning_pass"] and learning["arms"]==8 and learning["gates_passed"]==184
            and learning["committed_native_episodes"]==48 and learning["learning_episodes"]==16
            and learning["aborted_native_attempts"]==8 and learning["actual_head_updates"]>0
            and not learning["fresh_scientific_holdout_pass"] and not learning["material_training_authorized"]
            and len(learning["results"])==8 and len({(r["source"],r["arm"]) for r in learning["results"]})==8
            and all(r["learning_pass"] and len(r["gates"])==23 and all(r["gates"].values())
                    and r["head_updates"]>0 and r["committed_native_episodes"]==6 and r["learning_episodes"]==2
                    and r["aborted_native_attempts"]==1 for r in learning["results"]),
            "ingress full actual dev209 prerequisite")
    actual_prior=[r for r in learning["results"] if (r["source"],r["arm"])==(key,arm)]
    require(len(actual_prior)==1 and actual_prior[0]["learning"]["prior_checkpoint_sha256"]==a.checkpoint_pin
            and actual_prior[0]["learning"]["prior_continuation_sha256"]==a.continuation_pin
            and actual_prior[0]["boundary"]["prior_boundary"]==prior_report["boundary"],
            "ingress same measured dev208 baseline as dev209")


    summary=load(a.plasticity,"report.json");learned=load(a.learned,"report.json")
    require(summary["contract"]=="persistent-fresh-plasticity-probe-v1" and summary["status"]=="COMPLETED"
            and summary["measurement_pass"] and summary["retention_pass"] and summary["arms"]==16
            and summary["new_native_episodes"]==1792 and summary["actual_head_updates"]==128
            and summary["cohort_sha256"]==FRESH and not summary["new_skill_claimed"]
            and all(x["retention_pass"] for arms in summary["results"].values() for x in arms.values())
            and summary["results"][key][arm]["arms"]["plastic"]==learned
            and learned["learning_sha256"]==LEARNING==_hash(learned["learning"])
            and learned["checkpoints"]["held"]==CHECKPOINT and learned["head_updates"]==16
            and learned["boundary"]["new_episodes"]==112 and learned["boundary"]["learning_episodes"]==56,
            "perception revision exact actual dev210 learned proof")
    data,cohort=read_plan(a.fresh,a.prior)
    planned=schedule_rows(data,"plastic")
    require(cohort["data_sha256"]==FRESH and learned["learning"]["schedule"]==schedule_for(planned),
            "perception revision exact actual schedule")
    mapping={x["episode"]:r for x,r in zip(planned,data["practice"]+data["held"])}
    verifier_pin=_hash(["dev210-independent-graph-verifier",FRESH])
    require(verifier_pin==learned["learning"]["verifier_sha256"],"perception revision actual verifier pin")
    score=bind_episode_verifier(mapping,verifier,"perception revision exact historical payload")
    old_ingress=load(a.ingress,"report.json");raw=load(a.ingress,"fixtures.json");payloads=load(a.ingress,"inputs.json")
    excluded=set(load(a.fresh,"excluded.json"))
    excluded.update(r["structure"] for rows in data.values() for r in rows if r["structure"] is not None)
    audit_rows(raw,excluded,LAYOUT)
    expected=[[24,*r["payload"]] for r in raw]
    expected+=expected[:2]+[[25,211000+i] for i in range(8)]+[[98,211100]]
    require(len(excluded)==8394 and old_ingress["ingress_pass"] and len(old_ingress["gates"])==17
            and all(old_ingress["gates"].values()) and old_ingress["plan_sha256"]==INGRESS==_hash(old_ingress["plan"])
            and old_ingress["fixture_sha256"]==_hash(raw) and payloads==expected
            and old_ingress["plan"]["inputs_sha256"]==_hash(payloads),"perception revision exact actual ingress evidence")

    second,ex=cohorts(a.second)
    require(ex==sorted(exclusion(a.prior,a.fresh,a.ingress)),"second acquisition complete exclusions")
    revision_report=load(a.perception,"report.json")
    require(revision_report["revision_pass"] and len(revision_report["gates"])==16 and all(revision_report["gates"].values())
            and revision_report["revision_sha256"]==REVISION==_hash(revision_report["revision"])
            and revision_report["revision"]["prior_checkpoint_sha256"]==CHECKPOINT
            and revision_report["revision"]["new_symbol"]==24 and revision_report["revision"]["new_slot"]==16,
            "second acquisition exact actual perception revision")

    # External pin is the exact independently decoded actual job-log report
    # committed in the repo, not a hash asserted by the downloaded material.
    exact=load(Path(__file__).resolve().parents[1]/"evidence","v08-dev214-qualification-actual.json")
    proof=load(a.qualification,"report.json");seal=load(a.staged,"sealed.json")
    require(proof==exact and _hash(seal)==SEAL and proof["selected"]=="clone-214001-trained",
            "six-owner externally pinned actual qualification")
    proof_pin=_hash(exact)
    candidate=qualified(proof,seal,expected_report_sha256=proof_pin,expected_seal_sha256=SEAL)
    require(candidate["sha256"]==CHILD and candidate["manifest"]["weight_bytes"]==99284,
            "six-owner exact qualified child pin")
    wrong=refusal(lambda:qualified(proof,seal,expected_report_sha256="0"*64,expected_seal_sha256=SEAL),"externally pinned qualification")
    negative={**proof,"qualification_pass":False}
    failed=refusal(lambda:qualified(negative,seal,expected_report_sha256=_hash(negative),expected_seal_sha256=SEAL),
                   "actual positive independent qualification required")

    staging=load(a.six,"report.json")
    require(staging["contract"]=="six-owner-qualified-staging-probe-v1" and staging["status"]=="COMPLETED"
            and staging["staging_pass"] and len(staging["gates"])==15 and all(staging["gates"].values())
            and staging["plan_sha256"]==STAGING_PLAN==_hash(staging["plan"])
            and staging["qualification_sha256"]==QUALIFICATION==proof_pin and staging["candidate_sha256"]==CHILD
            and staging["native_population_episodes"]==0 and not staging["admission_authorized"],
            "six experiment exact actual dev215 staging")
    pins=load(a.mixed,"pins.json");raw=load(a.mixed,"raw.json");mixed=load(a.mixed,"data.json");ex=load(a.mixed,"excluded.json")
    prior_second,excluded=cohorts(a.second)
    expected_ex=set(excluded);expected_ex.update(r["structure"] for rows in prior_second.values() for r in rows)
    require(ex==sorted(expected_ex) and pins=={"contract":COHORT_CONTRACT,"status":"PREPARED",
            "excluded_count":8506,"new_structures":192,"excluded_sha256":_hash(ex),"raw_sha256":_hash(raw),
            "data_sha256":_hash(mixed),"practice_cases":104,"held_cases":104,
            "native_episodes":0,"admission_authorized":False}
            and pins["data_sha256"]==a.expected_cohort_sha256,"six experiment external fresh cohort pin")
    audit_six(raw,mixed,ex)

    proof216=load(a.assimilation,"report.json");records=load(a.assimilation,"records.json")
    exact216=load(Path(__file__).resolve().parents[1]/"evidence","v08-dev216-assimilation-actual.json")
    require({k:v for k,v in proof216.items() if k!="experiment"}==exact216
            and proof216["records_sha256"]==_hash(records) and proof216["experiment_sha256"]==_hash(proof216["experiment"]),
            "six admission externally pinned actual aggregate")

    proof217=load(a.admitted,"report.json")
    require(proof217["contract"]=="six-persistent-admission-probe-v1" and proof217["status"]=="COMPLETED"
            and proof217["admission_pass"] and len(proof217["gates"])==14 and all(proof217["gates"].values())
            and proof217["event_sha256"]==ADMISSION==_hash(proof217["event"])
            and proof217["event"]["current"]==ADMITTED_POP and proof217["event"]["heads_sha256"]==ADMITTED_HEADS
            and proof217["native_episodes"]==0 and not proof217["native_execution_authorized"],
            "six runtime actual positive admission")
    # Repeat fixed actual held cases for technical continuity, not fresh science.
    cases=[next(r for r in mixed["held"] if r["family"]==f) for f in ("21","22","23","24","opaque")]
    cases.append(next(r for r in mixed["held"] if r["family"]=="24" and r["expected"]!=cases[3]["expected"]))
    rows=[{"episode":f"dev218-{i}","payload":r["payload"],"seed":218101+i} for i,r in enumerate(cases)]
    lookup={s["episode"]:r for s,r in zip(rows,cases)}
    verifier_pin218=_hash(["dev218-independent-repeat-diagnostic",_hash(cases)])
    def verify(ep,payload):
        r=lookup[ep];require(payload==r["payload"],"six runtime independent exact payload")
        return verifier(r)
    proof218=load(a.executed,"report.json")
    exact218=load(Path(__file__).resolve().parents[1]/"evidence","v08-dev218-runtime-actual.json")
    require(proof218==exact218 and proof218["runtime_pass"] and len(proof218["gates"])==18
            and all(proof218["gates"].values()) and proof218["grant_sha256"]==PREVIOUS_GRANT
            and proof218["checkpoints"]["final"]==PREVIOUS_CHECKPOINT,"six plasticity exact actual dev218 proof")
    data219,pins219=read_fresh(a.new_cohort,a.second,a.mixed)
    require(pins219["data_sha256"]==a.fresh_pin,"six plasticity external fresh cohort pin")
    rows219=[{"episode":f"dev219-{phase}-{i}","payload":r["payload"],"seed":219400+1000*j+i}
             for j,phase in enumerate(("practice","held")) for i,r in enumerate(data219[phase])]
    lookup219={s["episode"]:r for s,r in zip(rows219,data219["practice"]+data219["held"])}
    verifier219=_hash(["dev219-independent-verifier",pins219["data_sha256"]])
    def verify219(ep,payload):
        r=lookup219[ep];require(payload==r["payload"],"six plasticity independent exact payload")
        return verifier(r)
    paired=load(a.paired,"report.json");recomputed=load(a.recomputed,"report.json")
    proof219=load(a.plastic_arm,"report.json");frozen219=load(a.frozen_arm,"report.json")
    require(paired==recomputed and _hash(paired)==a.expected_paired_sha256
            and paired["contract"]=="six-persistent-plasticity-probe-v1" and paired["status"]=="COMPLETED"
            and paired["measurement_pass"] is True and paired["retention_pass"] is True
            and all(v is True for v in paired["scientific"].values()) and paired["actual_native_episodes"]==416
            and paired["prior_checkpoint_sha256"]==PREVIOUS_CHECKPOINT and paired["cohort_sha256"]==a.fresh_pin,
            "six continuation actual independently recomputed positive paired retention")
    for mode,report in (("plastic",proof219),("frozen",frozen219)):
        require(report["mode"]==mode and report["measurement_pass"] and all(report["technical"].values())
                and report["actual_native_episodes"]==208 and report["grant_sha256"]==_hash(report["grant"])
                and paired["arms"][mode]=={"grant_sha256":report["grant_sha256"],"final_checkpoint":report["checkpoints"]["held"],
                                          "final_heads_sha256":report["final_heads_sha256"]},
                "six continuation exact actual arm pin")
    require(all(proof219["changed_weights"][o] and proof219["updates_by_owner"][o]>0 for o in MUTABLE)
            and frozen219["actual_head_updates"]==0,"six continuation actual evolved plastic source")
    a.output.mkdir(parents=True,exist_ok=False)
    original=Cooperation(a.opportunities/f"{key}.sqlite");audit=Cooperation(a.migrated/f"{key}-{arm}.sqlite")
    baseline=Cooperation(a.continuation/"live.sqlite");source_store=Cooperation(a.learned/"live.sqlite")
    revision_store=Cooperation(a.perception/"live.sqlite");fork=Cooperation(a.assimilation/"experimental.sqlite")
    admitted_store=Cooperation(a.admitted/"live.sqlite")
    executed_store=Cooperation(a.executed/'live.sqlite')
    plastic_store=Cooperation(a.plastic_arm/'live.sqlite')
    stores=(original,audit,baseline,source_store,revision_store,fork,admitted_store,executed_store,plastic_store)
    path=a.output/"segment-2.sqlite";live=Cooperation(path) if readback is None else None;app=None;child=None;runtime=None;finished=[]
    try:
        frozen=tuple(map(dbpin,stores))
        prior=ContinuationApplication.restore(baseline,original,audit,session,checkpoint,**opts)
        app=LearningApplication.restore(source_store,prior,expected_learning_sha256=LEARNING,
                expected_checkpoint_sha256=CHECKPOINT,verifier_sha256=verifier_pin,verifier=score)
        view=PerceptionRevision(revision_store,app,payloads,expected_revision_sha256=REVISION)
        require(view.event==revision_report["revision"] and app._boundary==learned["boundary"],"six runtime exact source")
        def make_peer():
            nonlocal child
            child=SecondSkillCandidate(a.staged/"candidates"/proof["selected"],expected_sha256=CHILD,weight_budget_bytes=MAX_CHILD_BYTES)
            return SecondSkillPeer(NEW_OWNER,child,proof,seal,expected_report_sha256=proof_pin,expected_seal_sha256=SEAL)
        require(app.prepare()["resident_bytes"]==792212,"six runtime actual experiment reconstruction")
        peer=make_peer()
        authority=_hash(["dev216-bounded-experimental-assimilation",STAGING_PLAN,pins["data_sha256"],CHECKPOINT])
        exp=SixExperiment(fork,view,peer,mixed,staging=staging,expected_staging_sha256=_hash(staging),
                       expected_cohort_sha256=pins["data_sha256"],authority_sha256=authority,
                       expected_checkpoint_sha256=proof216["checkpoints"]["held"])
        require(exp.count==208 and exp.steps==76,"six runtime exact measured ancestry")
        require(app.release()["resident_bytes"]==0,"six runtime release reconstructed experiment")
        child.assert_live();child.t.clear()
        admission=SixAdmission(admitted_store,view,exp,proof216,expected_event_sha256=ADMISSION)
        require(admission.event==proof217["event"] and _head_pin(admission.bases)==ADMITTED_HEADS,"six runtime exact admission")

        grant=grant_for(admission,rows,authority_sha256=_hash(["dev218-explicit-frozen-execution",ADMISSION]),
                        verifier_sha256=verifier_pin218,oracle_id="six218")
        grant_pin=_hash(grant)
        ropts=dict(expected_grant_sha256=grant_pin,verifier_sha256=verifier_pin218,verifier=verify)
        require(grant==proof218["grant"] and grant_pin==PREVIOUS_GRANT,"six plasticity exact measured previous grant")
        previous=SixRuntime(executed_store,admission,rows,grant,expected_checkpoint_sha256=PREVIOUS_CHECKPOINT,**ropts)
        require(previous.checkpoint()==PREVIOUS_CHECKPOINT,"six plasticity actual prior checkpoint")
        segment=plan_segment(previous,rows219,mode=a.mode,expected_prior_checkpoint_sha256=PREVIOUS_CHECKPOINT,
                             authority_sha256=_hash(["dev219-explicit-paired-segment",a.mode,a.fresh_pin,PREVIOUS_CHECKPOINT]),
                             verifier_sha256=verifier219,oracle_id="six219")
        spin=_hash(segment);sopts=dict(expected_grant_sha256=spin,verifier_sha256=verifier219,verifier=verify219)
        require(segment==proof219["grant"] and spin==proof219["grant_sha256"],"six continuation exact actual dev219 grant")
        learned219=SixPlasticity(plastic_store,previous,rows219,segment,
                   expected_checkpoint_sha256=proof219["checkpoints"]["held"],**sopts)
        require(learned219.count==208 and learned219.steps==proof219["actual_head_updates"]
                and _head_pin(learned219.current_heads)==proof219["final_heads_sha256"],
                "six continuation exact actual evolved checkpoint")
        runtime=learned219
        initial_heads=dict(learned219.current_heads)
        # Repeat fixed already used dev219 held inputs. No new science.
        held=[next(r for r in data219["held"] if r["family"]==f) for f in ("21","22","23","24","opaque")]
        held.append(next(r for r in data219["held"] if r["family"]=="24" and r["expected"]!=held[3]["expected"]))
        practice=[held[2],held[3]]
        diagnostics=practice+held;reports=[];parent=learned219
        if readback is not None:
            readback(a,learned219,diagnostics)
            require(tuple(map(dbpin,stores))==frozen,"shortest ingress all upstream source stores unchanged")
            return
        import sqlite3
        for ordinal in (2,3):
            if ordinal==3:
                finished.append(live);path=a.output/"segment-3.sqlite";live=Cooperation(path)
            parent.live.db.backup(live.db)
            rr=[{"episode":f"dev220-segment-{ordinal}-{i}","payload":case["payload"],
                 "seed":220000+100*ordinal+i,"learn":i<2} for i,case in enumerate(diagnostics)]
            segment_mapping={x["episode"]:case for x,case in zip(rr,diagnostics)}
            verify_segment=bind_episode_verifier(segment_mapping,verifier,"six continuation independent exact payload")
            prior_pin=parent.checkpoint();prior_heads=dict(parent.current_heads);prior_guard=dbpin(parent.live)
            authority=_hash(["dev220-explicit-successor",ordinal,prior_pin,a.expected_paired_sha256])
            vpin=_hash(["dev220-independent-repeat-verifier",ordinal,_hash(diagnostics)])
            grant220=plan_continuation(parent,rr,mutable_owners=list(MUTABLE),expected_prior_checkpoint_sha256=prior_pin,
                         authority_sha256=authority,verifier_sha256=vpin,oracle_id=f"six220-{ordinal}")
            pin220=_hash(grant220);opts220=dict(expected_grant_sha256=pin220,verifier_sha256=vpin,verifier=verify_segment)
            runtime=SixContinuation(live,parent,rr,grant220,**opts220)
            genesis=runtime.checkpoint();old_head=runtime.tables[2]
            require(runtime.bases==prior_heads and grant220["heads_sha256"]==_head_pin(prior_heads)
                    and grant220["ordinal"]==ordinal,"six continuation actual evolved successor bases")
            wrong_checkpoint=refusal(lambda:plan_continuation(parent,rr,mutable_owners=list(MUTABLE),
                        expected_prior_checkpoint_sha256="0"*64,authority_sha256=authority,
                        verifier_sha256=vpin,oracle_id=f"six220-{ordinal}"),"exact cold predecessor checkpoint")
            require(runtime.prepare(make_peer())["resident_bytes"]==891496,"six continuation exact six material load")
            before=dbpin(live)
            def deny(action,a,b,c,d):
                if action==sqlite3.SQLITE_UPDATE and a==old_head:return sqlite3.SQLITE_DENY
                return sqlite3.SQLITE_OK
            live.db.set_authorizer(deny);aborted=False
            try:runtime.run(rr[0]["episode"],rr[0]["payload"])
            except sqlite3.DatabaseError:aborted=True
            finally:live.db.set_authorizer(None)
            require(aborted and dbpin(live)==before and runtime.checkpoint()==genesis and runtime.current_heads==prior_heads
                    and runtime.steps==runtime.count==0,"six continuation actual atomic rollback")
            first=runtime.run(rr[0]["episode"],rr[0]["payload"]);first_pin=runtime.checkpoint()
            # Simulate lost response: retain genesis externally despite
            # successful commit. Drop material and reopen the database.
            runtime._release();live.close();live=Cooperation(path)
            stale=refusal(lambda:SixContinuation(live,parent,rr,grant220,expected_checkpoint_sha256=genesis,**opts220),
                          "exact external checkpoint")
            wrong_intent=refusal(lambda:SixContinuation.recover_one(live,parent,rr,grant220,
                           previous_checkpoint_sha256=genesis,episode=rr[1]["episode"],payload=rr[1]["payload"],**opts220),
                           "exact one-step recovery intent")
            runtime,recovered=SixContinuation.recover_one(live,parent,rr,grant220,
                        previous_checkpoint_sha256=genesis,episode=rr[0]["episode"],payload=rr[0]["payload"],**opts220)
            require(runtime.checkpoint()==first_pin and recovered["receipt_sha256"]==_hash({k:v for k,v in first.items() if k!="historical"})
                    and runtime.count==1,"six continuation exact recovered committed receipt")
            require(runtime.prepare(make_peer())["resident_bytes"]==891496,"six continuation recovered material")
            results=[first];practice_cp=None;practice_heads=None;practice_steps=None
            for i,row in enumerate(rr[1:],1):
                results.append(runtime.run(row["episode"],row["payload"]))
                if i==1:
                    practice_cp=runtime.checkpoint();practice_heads=dict(runtime.current_heads);practice_steps=runtime.steps
                    require(runtime.release()["resident_bytes"]==0,"six continuation practice cold release")
                    live.close();live=Cooperation(path)
                    runtime=SixContinuation(live,parent,rr,grant220,expected_checkpoint_sha256=practice_cp,**opts220)
                    require(runtime.prepare(make_peer())["resident_bytes"]==891496,"six continuation held cold restore")
            final=runtime.checkpoint()
            require(runtime.current_heads==practice_heads and runtime.steps==practice_steps and practice_steps>=2,
                    "six continuation actual practice-only local steps")
            require(runtime.release()["resident_bytes"]==0,"six continuation final release")
            live.close();live=Cooperation(path)
            runtime=SixContinuation(live,parent,rr,grant220,expected_checkpoint_sha256=final,**opts220)
            multi=refusal(lambda:SixContinuation.recover_one(live,parent,rr,grant220,previous_checkpoint_sha256=genesis,
                           episode=rr[-1]["episode"],payload=rr[-1]["payload"],**opts220),"exact one-step recovery intent")
            correct=[];causal=True;updates=[]
            for row,case,returned in zip(rr,diagnostics,results):
                read=runtime.replay(row["episode"]);receipt=read["receipt"]
                require(read["receipt_sha256"]==_hash({k:v for k,v in returned.items() if k!="historical"}),
                        "six continuation actual replay")
                correct.append(receipt["released"]==([case["expected"]] if case["expected"] is not None else None))
                if not row["learn"]:
                    require(not receipt["updates"] and not receipt["shot_ids"],"six continuation held frozen")
                    if case["family"] in ("23","24"):
                        o={"23":"learned","24":"learned-second"}[case["family"]]
                        c=receipt["serial_causal"]
                        causal=causal and receipt["self_activated"]==receipt["members"]==[o] and c["independent_competence"][o] and c["participation_credit"][o]==1.
                    elif case["family"]=="opaque":
                        causal=causal and not receipt["members"] and receipt["serial_causal"]["actual"]["native_forwards"]==0
                    else:causal=causal and not(set(receipt["members"])&set(MUTABLE))
                updates.extend(receipt["updates"])
            require(all(correct) and causal,"six continuation repeated diagnostics retained")
            # Real updates can be FP32-saturated; require ancestry/revision
            # advancement for both owners, not arbitrary numerical movement.
            advanced={o:runtime.current_heads[o,""][1]>prior_heads[o,""][1] for o in MUTABLE}
            gates={"actual_evolved_bases":runtime.bases==prior_heads,"explicit_wrong_checkpoint_refused":wrong_checkpoint,
                   "actual_atomic_rollback":aborted,"stale_refused":stale,"wrong_recovery_intent_refused":wrong_intent,
                   "one_step_recovered":recovered["historical"],"multi_step_recovery_refused":multi,
                   "actual_complete_eight":runtime.count==len(rr)==8,
                   "all_actual_step_coverage":runtime.steps==len(updates) and all(advanced.values()),
                   "exact_old_four":all(runtime.current_heads[k]==v for k,v in prior_heads.items() if k[0] not in MUTABLE),
                   "held_frozen":runtime.current_heads==practice_heads and runtime.steps==practice_steps,
                   "all_repeated_diagnostics":all(correct) and causal,
                   "prior_store_unchanged":dbpin(parent.live)==prior_guard,
                   "same_session_history":live.db.execute("SELECT COUNT(*) FROM social_episodes_v1 WHERE session=?",(session,)).fetchone()[0]==1330+(ordinal-1)*8,
                   "atomic_nine_checkpoints":live.db.execute("SELECT COUNT(*) FROM "+runtime.tables[1]).fetchone()[0]==9,
                   "cold_final":runtime.resources()["resident_bytes"]==0}
            require(all(gates.values()),"six continuation actual segment proof")
            reports.append({"ordinal":ordinal,"grant":grant220,"grant_sha256":pin220,
                        "prior_checkpoint_sha256":prior_pin,"prior_heads_sha256":_head_pin(prior_heads),
                        "checkpoints":{"genesis":genesis,"recovered":first_pin,"practice":practice_cp,"final":final},
                        "final_heads_sha256":_head_pin(runtime.current_heads),"actual_native_episodes":8,
                        "actual_head_updates":runtime.steps,"advanced":advanced,"gates":gates})
            parent=runtime
        require(reports[1]["prior_checkpoint_sha256"]==reports[0]["checkpoints"]["final"]
                and reports[1]["prior_heads_sha256"]==reports[0]["final_heads_sha256"]
                and tuple(map(dbpin,stores))==frozen,"six continuation exact complete chained ancestry")
        report={"contract":"six-reusable-continuation-probe-v1","status":"COMPLETED","continuation_pass":True,
                "paired_proof_sha256":a.expected_paired_sha256,"prior_checkpoint_sha256":proof219["checkpoints"]["held"],
                "initial_heads_sha256":_head_pin(initial_heads),"segments":reports,"actual_native_episodes":16,
                "actual_head_updates":sum(r["actual_head_updates"] for r in reports),
                "aborted_native_attempts":2,"all_prior_stores_unchanged":True,"diagnostic_only":True,
                "new_skill_claimed":False,"admission_authorized":False}
        _write(a.output/"report.json",report);print(json.dumps(report,indent=2))
    finally:
        if runtime is not None:runtime._release()
        elif app is not None:app._release_material()
        if child is not None:child.t.clear()
        if live is not None:live.close()
        for h in finished:h.close()
        for h in stores:h.close()

if __name__=="__main__":main()
