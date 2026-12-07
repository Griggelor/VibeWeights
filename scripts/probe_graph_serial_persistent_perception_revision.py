"""dev212 actual persistent encoder revision on measured dev210 plastic state.

One canonical pilot; use exact dev211 observed ingress, no new native
episodes. Cold restore, explicit authority, rollback and old-loader refusal.
"""
import argparse,json,sqlite3
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_persistent_continuation import ContinuationApplication
from vibeweights.serial_persistent_learning import LearningApplication,schedule_for
from vibeweights.serial_persistent_ingress import plan_ingress
from vibeweights.serial_persistent_perception_revision import plan_revision,commit_revision,PerceptionRevision,EVENT,HEAD
from vibeweights.serial_perception_migration import encode
from vibeweights.majority_curriculum import audit_rows
from probe_graph_serial_persistent_revision import PINS,COMPARISON,load
from probe_graph_serial_persistent_runtime import EVENTS
from probe_graph_serial_persistent_retention import read_cohorts
from probe_graph_serial_perception_runtime import CURRENT_PINS,AUTH,PER,FULL_CAP
from probe_graph_serial_selection_readback import dbpin,require,refusal
from probe_graph_serial_opportunity import verifier
from probe_graph_serial_persistent_plasticity import read_plan,schedule_rows

COHORT="e6e13bc4fedf55bfe497f37024e634210e0cf3278f5baddef0f05b7831df91aa"
FRESH="1ceefa9a1cba9eba1f7ae7d98415b2cb3699e604a3df743f32dc02307f913b6d"
LEARNING="dc4099da19a405523910a636a7514dafa28f87f6f161f5165c211d2cec411a94"
CHECKPOINT="a9b7bc317573678116a32ff18b26bedd82b05294051442214b57ccc7edd87c33"
INGRESS="3d3bf04ce00ade2e053359e0b13c7b07db0705cb6eb4bf161d5e86003dbb704d"
LAYOUT=(("holdout",8,4),("holdout",11,4))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("source","opportunities","request_evidence","models","cohorts","migrated","comparison","revision",
              "prior","fresh","retention","continuation","continuation_summary","learning_summary","learned","plasticity","ingress","output"):
        p.add_argument("--"+n,type=Path,required=True)
    for n in ("key","arm","continuation-pin","checkpoint-pin"):p.add_argument("--"+n,required=True)
    a=p.parse_args();torch.set_num_threads(2)
    require((a.key,a.arm)==("paired-redundant-archive-a","clone-trained"),"perception revision canonical pilot")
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
    a.output.mkdir(parents=True,exist_ok=False)
    original=Cooperation(a.opportunities/f"{key}.sqlite");audit=Cooperation(a.migrated/f"{key}-{arm}.sqlite")
    baseline=Cooperation(a.continuation/"live.sqlite");source_store=Cooperation(a.learned/"live.sqlite")
    path=a.output/"live.sqlite";live=Cooperation(path)
    try:
        frozen=tuple(map(dbpin,(original,audit,baseline,source_store)))
        prior=ContinuationApplication.restore(baseline,original,audit,session,checkpoint,**opts)
        ropts=dict(expected_learning_sha256=LEARNING,expected_checkpoint_sha256=CHECKPOINT,verifier_sha256=verifier_pin,verifier=score)
        app=LearningApplication.restore(source_store,prior,**ropts)
        require(app._boundary==learned["boundary"] and app.resources()["resident_bytes"]==0,"perception revision actual cold state")
        heads=app._current.copy();old=app._plan["migration"]["registry"].copy()
        source_store.db.backup(live.db)
        proposal=plan_ingress(app,payloads,expected_checkpoint_sha256=CHECKPOINT,expected_inputs_sha256=_hash(payloads),seed=211102)
        require(proposal["proposals"]==old_ingress["plan"]["proposals"],"perception revision same neutral proposal on learned heads")
        event=plan_revision(app,payloads,checkpoint_sha256=CHECKPOINT,inputs_sha256=_hash(payloads),
                ingress_sha256=_hash(proposal),authority_sha256=_hash(["dev212-explicit-encoder-host",CHECKPOINT]),seed=211102)
        pin=_hash(event);before=dbpin(live)
        wrong=refusal(lambda:commit_revision(live,app,payloads,event,expected_revision_sha256="0"*64),"explicit event pin")
        require(dbpin(live)==before,"perception revision denied write unchanged")
        # A conflicting table must be rejected before any revision write.
        live.db.execute("CREATE TABLE "+HEAD+"(conflict TEXT)");live.db.commit()
        # The source guard must refuse the pre-existing conflict before writes.
        conflict=dbpin(live)
        refused=refusal(lambda:commit_revision(live,app,payloads,event,expected_revision_sha256=pin),"extension schema")
        require(dbpin(live)==conflict and not live.db.execute("SELECT 1 FROM sqlite_master WHERE name=?",(EVENT,)).fetchone(),
                "perception revision conflicting schema no partial write")
        live.db.execute("DROP TABLE "+HEAD);live.db.commit()
        require(dbpin(live)==before,"perception revision restored exact baseline")
        require(commit_revision(live,app,payloads,event,expected_revision_sha256=pin)==pin,"perception revision actual commit")
        live.close();live=Cooperation(path)
        view=PerceptionRevision(live,app,payloads,expected_revision_sha256=pin)
        old_exact=all(view.encode([int(k),1])==encode(old,[int(k),1]) for k in old if int(k) in (77,98,99))
        # For known graph transports use actual historical inputs, not malformed dummy graph payloads.
        old_exact=old_exact and all(view.encode(r["payload"])==encode(old,r["payload"]) for rows in data.values() for r in rows)
        z=view.encode(payloads[0]);j=event["new_slot"]
        prior_receipts=source_store.db.execute("SELECT episode,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid",(session,)).fetchall()
        legacy=refusal(lambda:LearningApplication.restore(live,prior,**ropts),"complete immutable prior history")
        second=refusal(lambda:commit_revision(live,app,payloads,event,expected_revision_sha256=pin),"extension schema")
        stale=refusal(lambda:PerceptionRevision(live,app,payloads,expected_revision_sha256="0"*64),"exact event pin")
        opaque=refusal(lambda:view.encode([25,211000]),"unknown symbol")
        old_refused=refusal(lambda:encode(old,payloads[0]),"unknown symbol")
        replay=all(view.replay(ep)["receipt_sha256"]==sha for ep,sha in (prior_receipts[0],prior_receipts[-1]))
        gates={"actual_dev210_source":True,"current_heads_exact":app._current==heads,"explicit_pin_refusal":wrong,
               "conflict_refusal":refused,"cold_readback":view.pin==pin,"old_impulses_exact":old_exact,
               "new_neutral_impulse":z[j]==1. and sum(z)==1. and all(w[j]==0. for w,_,_,_ in heads.values()),
               "opaque_refused":opaque,"old_encoder_refuses_new":old_refused,"legacy_runtime_refused":legacy,
               "second_revision_refused":second,"stale_pin_refused":stale,
               "all_1116_prior_episodes":len(prior_receipts)==1116 and replay,
               "source_stores_unchanged":tuple(map(dbpin,(original,audit,baseline,source_store)))==frozen,
               "no_native_authority":not any(event[k] for k in ("native_execution_authorized","learning_authorized","admission_authorized")),
               "no_native_allocations":app.resources()["resident_bytes"]==0}
        report={"contract":"persistent-perception-revision-probe-v1","status":"COMPLETED","source":key,"arm":arm,
                "revision_pass":all(gates.values()),"gates":gates,"revision_sha256":pin,"revision":event,
                "native_episodes":0,"native_allocations":0,"learning_authorized":False}
        _write(a.output/"report.json",report);print(json.dumps(report,indent=2))
    finally:
        for h in (live,source_store,baseline,original,audit):h.close()

if __name__=="__main__":main()
