"""Actual dev216 six-owner assimilation in separate experimental store.

No scientific run before the external fresh cohort pin. Same actual dev212
checkpoint and qualified dev215 peer, old weights frozen, newcomer-only
local social updates. Preserve negative scientific outcomes.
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


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("source","opportunities","request_evidence","models","cohorts","migrated","comparison","revision",
              "prior","fresh","retention","continuation","continuation_summary","learning_summary","learned","plasticity","ingress",
              "perception","second","staged","qualification","six","mixed","output"):p.add_argument("--"+n,type=Path,required=True)
    for n in ("key","arm","continuation-pin","checkpoint-pin","expected-cohort-sha256"):p.add_argument("--"+n,required=True)
    a=p.parse_args();torch.set_num_threads(2)
    require((a.key,a.arm)==("paired-redundant-archive-a","clone-trained"),"six experiment canonical actual source")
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
    def score(ep,payload):
        r=mapping[ep];require(payload==r["payload"],"perception revision exact historical payload")
        return verifier(r)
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
    a.output.mkdir(parents=True,exist_ok=False)
    original=Cooperation(a.opportunities/f"{key}.sqlite");audit=Cooperation(a.migrated/f"{key}-{arm}.sqlite")
    baseline=Cooperation(a.continuation/"live.sqlite");source_store=Cooperation(a.learned/"live.sqlite")
    revision_store=Cooperation(a.perception/"live.sqlite");stores=(original,audit,baseline,source_store,revision_store)
    forkpath=a.output/"experimental.sqlite";host=Cooperation(forkpath);app=None;child=None
    try:
        frozen=tuple(map(dbpin,stores))
        prior=ContinuationApplication.restore(baseline,original,audit,session,checkpoint,**opts)
        app=LearningApplication.restore(source_store,prior,expected_learning_sha256=LEARNING,
                expected_checkpoint_sha256=CHECKPOINT,verifier_sha256=verifier_pin,verifier=score)
        view=PerceptionRevision(revision_store,app,payloads,expected_revision_sha256=REVISION)
        require(view.event==revision_report["revision"] and app._boundary==learned["boundary"],"six experiment exact source")
        heads=app._current.copy()
        authority=_hash(["dev216-bounded-experimental-assimilation",STAGING_PLAN,pins["data_sha256"],CHECKPOINT])
        def prepare(expected=None):
            nonlocal child
            require(app.prepare()["resident_bytes"]==792212,"six experiment actual old material")
            child=SecondSkillCandidate(a.staged/"candidates"/proof["selected"],expected_sha256=CHILD,weight_budget_bytes=MAX_CHILD_BYTES)
            peer=SecondSkillPeer(NEW_OWNER,child,proof,seal,expected_report_sha256=proof_pin,expected_seal_sha256=SEAL)
            return SixExperiment(host,view,peer,mixed,staging=staging,expected_staging_sha256=_hash(staging),
                       expected_cohort_sha256=pins["data_sha256"],authority_sha256=authority,expected_checkpoint_sha256=expected)
        experiment=prepare()
        raw_refusal=refusal(lambda:experiment.pop.run(SESSION,"unauthorized",[1.]+[0.]*31,[24,1],
                            lambda v:(False,0.),oracle_id="six216",member_budget=6,serial_budget=experiment.record["budget"]),
                            "explicit scheduled natural execution")
        results={};checkpoints={};steps_at_practice=0
        for phase in ("practice","held"):
            print("six experiment phase",phase,flush=True)
            out=[]
            for row in mixed[phase]:
                rr=experiment.run(row,verifier(row))
                r={k:v for k,v in rr.items() if k!="historical"};s=r["serial_causal"]
                require(not rr["historical"] and all(u["owner"]==NEW_OWNER for u in r["updates"]),
                        "six experiment actual newcomer-only updates")
                require(all(s["actual"][k]<=s["planned"][k]<=s["budget"][k] for k in s["actual"]),
                        "six experiment actual resource bounds")
                correct=(r["released"]==[row["expected"]]) if row["expected"] is not None else r["released"] is None
                out.append({"episode":r["episode"],"receipt_sha256":_hash(r),"family":row["family"],
                            "structure":row["structure"],"expected":row["expected"],"released":r["released"],
                            "correct":correct,"members":r["members"],"self_activated":r["self_activated"],
                            "shot_ids":r["shot_ids"],"updates":r["updates"],"actual":s["actual"],
                            "new_independent":s["independent_competence"].get(NEW_OWNER,False),
                            "new_causal":s["participation_credit"].get(NEW_OWNER,0.),
                            "new_score":r["scores"][NEW_OWNER]})
            results[phase]=out;cp=experiment.checkpoint();checkpoints[phase]=cp
            if phase=="practice":steps_at_practice=experiment.steps
            else:require(experiment.steps==steps_at_practice,"six experiment exact held freeze")
            require(app._current==heads,"six experiment old source heads frozen")
            require(app.release()["resident_bytes"]==0,"six experiment old release")
            child.assert_live();child.t.clear()
            host.close();host=Cooperation(forkpath)
            experiment=prepare(cp)
            require(experiment.checkpoint()==cp,"six experiment exact cold readback")
        require(experiment.count==208 and experiment.steps==steps_at_practice,"six experiment complete actual schedule")
        held_rows=results["held"];families={}
        for family in FAMILIES:
            rs=[r for r in held_rows if r["family"]==family]
            families[family]={"cases":len(rs),"correct":sum(r["correct"] for r in rs),
                        "new_membership":sum(NEW_OWNER in r["members"] for r in rs),
                        "new_natural":sum(NEW_OWNER in r["self_activated"] for r in rs),
                        "new_independent":sum(r["new_independent"] for r in rs),
                        "new_causal":sum(r["new_causal"]==1. for r in rs),
                        "old_membership":sum(bool(set(r["members"])-{NEW_OWNER}) for r in rs),
                        "native_forwards":sum(r["actual"]["native_forwards"] for r in rs)}
        science={f"retain_{f}":families[f]["correct"]==families[f]["cases"]==16 for f in ("21","22","23")}
        n=families["24"];o=families["opaque"]
        science.update(new24_all_correct=n["correct"]==n["cases"]==48,
                       new24_natural_causal=n["new_natural"]==n["new_independent"]==n["new_causal"]==48,
                       new24_no_old=n["old_membership"]==0,
                       no_new_on_old_or_opaque=all(families[f]["new_membership"]==0 for f in ("21","22","23","opaque")),
                       opaque_abstains=o["correct"]==o["cases"]==8 and o["old_membership"]==0 and o["native_forwards"]==0,
                       actual_new_head_learning=steps_at_practice>0)
        require(app.release()["resident_bytes"]==0,"six experiment final release")
        child.assert_live();child.t.clear();view._check()
        gates={"actual_complete_208":experiment.count==208,"actual_held_frozen":all(not r["updates"] and not r["shot_ids"] for r in held_rows),
               "actual_new_owner_only":all(u["owner"]==NEW_OWNER for rows in results.values() for r in rows for u in r["updates"]),
               "actual_two_cold_restarts":len(checkpoints)==2,"unauthorized_run_refused":raw_refusal,
               "old_heads_exact":app._current==heads,"old_source_stores_exact":tuple(map(dbpin,stores))==frozen,
               "all_prior_1116":source_store.db.execute("SELECT COUNT(*) FROM social_episodes_v1 WHERE session=?",(session,)).fetchone()[0]==1116,
               "no_native_weights_resident":app.resources()["resident_bytes"]==0 and not child.t}
        require(all(gates.values()),"six experiment complete technical evidence")
        report={"contract":"six-owner-assimilation-probe-v1","status":"COMPLETED","measurement_pass":True,
                "assimilation_pass":all(science.values()),"technical":gates,"scientific":science,"held":families,
                "cohort_sha256":pins["data_sha256"],"staging_plan_sha256":STAGING_PLAN,
                "experiment":experiment.record,"experiment_sha256":_hash(experiment.record),
                "checkpoints":checkpoints,"actual_population_episodes":208,"actual_new_head_updates":steps_at_practice,
                "records_sha256":_hash(results),"admission_authorized":False}
        _write(a.output/"records.json",results);_write(a.output/"report.json",report)
        print(json.dumps({k:v for k,v in report.items() if k!="experiment"},indent=2))
    finally:
        if app is not None:app._release_material()
        if child is not None:child.t.clear()
        host.close()
        for h in stores:h.close()

if __name__=="__main__":main()
