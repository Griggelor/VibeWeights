"""dev215 actual qualified sixth-peer preflight on unchanged dev212 source.

Pinned actual dev214 report and selected material only; no population
revision, no new population episode, no training or synthetic receipts.
"""
import argparse,json
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_persistent_continuation import ContinuationApplication
from vibeweights.serial_persistent_learning import LearningApplication,schedule_for
from vibeweights.serial_persistent_perception_revision import PerceptionRevision
from vibeweights.serial_second_skill import checker
from vibeweights.serial_second_readout import SecondSkillCandidate,MAX_CHILD_BYTES
from vibeweights.serial_second_peer import qualified,SecondSkillPeer,plan_six_owner,expanded_heads,NEW_OWNER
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

SEAL="45bcb02beb8727ab056e97727cac38de0179729dd7a3b3ac54e88d99add87f9d"
CHILD="122e02a9a1fb4e1a09dd65ddb77ef06f571a33addc292fafd29563b61420e8b8"
WEIGHT_CAP=2**20
EPISODE_CAP={"subsets":64,"owner_steps":192,"native_forwards":224,"buffer_bytes":2**25,
             "activation_bytes":8192,"events":512,"oracle_calls":64}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("source","opportunities","request_evidence","models","cohorts","migrated","comparison","revision",
              "prior","fresh","retention","continuation","continuation_summary","learning_summary","learned","plasticity","ingress",
              "perception","second","staged","qualification","output"):p.add_argument("--"+n,type=Path,required=True)
    for n in ("key","arm","continuation-pin","checkpoint-pin"):p.add_argument("--"+n,required=True)
    a=p.parse_args();torch.set_num_threads(2)
    require((a.key,a.arm)==("paired-redundant-archive-a","clone-trained"),"six-owner canonical actual source")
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
    a.output.mkdir(parents=True,exist_ok=False)
    original=Cooperation(a.opportunities/f"{key}.sqlite");audit=Cooperation(a.migrated/f"{key}-{arm}.sqlite")
    baseline=Cooperation(a.continuation/"live.sqlite");source_store=Cooperation(a.learned/"live.sqlite")
    revision_store=Cooperation(a.perception/"live.sqlite");stores=(original,audit,baseline,source_store,revision_store)
    app=None;child=None
    try:
        frozen=tuple(map(dbpin,stores))
        prior=ContinuationApplication.restore(baseline,original,audit,session,checkpoint,**opts)
        app=LearningApplication.restore(source_store,prior,expected_learning_sha256=LEARNING,
                expected_checkpoint_sha256=CHECKPOINT,verifier_sha256=verifier_pin,verifier=score)
        view=PerceptionRevision(revision_store,app,payloads,expected_revision_sha256=REVISION)
        require(view.event==revision_report["revision"] and app._boundary==learned["boundary"],"six-owner exact actual source")
        heads=app._current.copy()
        require(app.prepare()["resident_bytes"]==792212,"six-owner actual old prepared material")
        child=SecondSkillCandidate(a.staged/"candidates"/proof["selected"],expected_sha256=CHILD,weight_budget_bytes=MAX_CHILD_BYTES)
        peer=SecondSkillPeer(NEW_OWNER,child,proof,seal,expected_report_sha256=proof_pin,expected_seal_sha256=SEAL)
        require(sum(t.numel()*t.element_size() for t in child.t.values())==99284
                and all(t.data_ptr()!=v.data_ptr() for t in child.t.values() for v in app._child.t.values()),
                "six-owner actual independent new material")
        cases=[r["payload"] for r in data["held"]+second["held"]]
        plan=plan_six_owner(view,peer,cases,weight_budget_bytes=WEIGHT_CAP,episode_budget=EPISODE_CAP)
        head_rows=expanded_heads(heads,app._pop.cores)
        wrong_cap=refusal(lambda:plan_six_owner(view,peer,cases,weight_budget_bytes=891495,episode_budget=EPISODE_CAP),
                          "weight cap")
        bad_episode={**EPISODE_CAP,"subsets":63}
        wrong_episode=refusal(lambda:plan_six_owner(view,peer,cases[:1],weight_budget_bytes=WEIGHT_CAP,episode_budget=bad_episode),
                              "full intervention cap")
        # Actual isolated native peer ABI diagnostics on previously qualified
        # inputs. Not new science and not serial population execution.
        diagnostics=[]
        for r in second["held"]:
            p=r["payload"];v,n,b=peer.resolve(None,None,p)
            require(n==1 and b==peer.cost(p)["buffer_bytes"] and v in (-1.,1.),
                    "six-owner actual peer native accounting")
            diagnostics.append({"payload_sha256":_hash(p),"value":v,"native_forwards":n,"buffer_bytes":b,
                                "verified":checker(p,int(v>0))})
        abstain=all(peer.resolve(None,None,r["payload"])==(0.,0,0) for r in data["held"])
        require(app.release()["resident_bytes"]==0,"six-owner actual old material release")
        child.assert_live();child.t.clear();view._check()
        prior_episodes=source_store.db.execute("SELECT COUNT(*) FROM social_episodes_v1 WHERE session=?",(session,)).fetchone()[0]
        gates={"actual_positive_qualification":True,"wrong_pin_refused":wrong,"negative_refused":failed,
               "actual_six_materials":plan["projected_owned_bytes"]==891496,
               "exact_25_old_heads":all(head_rows[k]==v for k,v in heads.items()) and app._current==heads,
               "exact_11_neutral_heads":len(head_rows)==36 and all(v==(tuple([0.]*32),0,"","neutral") for k,v in head_rows.items() if k not in heads),
               "complete_64_subsets":plan["full_subset_max"]["subsets"]==64 and plan["full_subset_max"]["owner_steps"]==192,
               "weight_cap_refused":wrong_cap,"episode_cap_refused":wrong_episode,
               "actual_peer_48_correct":len(diagnostics)==48 and all(r["verified"] for r in diagnostics),
               "new_peer_old_abstains":abstain,"actual_1116_history":prior_episodes==1116,
               "all_stores_unchanged":tuple(map(dbpin,stores))==frozen,
               "no_population_authority":not any(plan[k] for k in ("runtime_changed","admission_authorized","learning_authorized")),
               "cold_release":app.resources()["resident_bytes"]==0 and not child.t}
        result={"contract":"six-owner-qualified-staging-probe-v1","status":"COMPLETED","staging_pass":all(gates.values()),
                "gates":gates,"plan":plan,"plan_sha256":_hash(plan),"qualification_sha256":proof_pin,"seal_sha256":SEAL,
                "candidate_sha256":CHILD,"native_peer_diagnostics":48,"native_population_episodes":0,
                "diagnostic_sha256":_hash(diagnostics),"admission_authorized":False}
        _write(a.output/"report.json",result);_write(a.output/"diagnostics.json",diagnostics)
        print(json.dumps(result,indent=2))
    finally:
        if app is not None:app._release_material()
        if child is not None:child.t.clear()
        for h in stores:h.close()

if __name__=="__main__":main()
