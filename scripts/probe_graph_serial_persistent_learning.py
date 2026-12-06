"""dev209: actual newcomer social-head SGD on measured dev208 continuation.

This is a technical repeated-case diagnostic, not new skill acquisition or
a fresh scientific test. No original owner update, no material training.
"""
import argparse,json,sqlite3
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_persistent_continuation import ContinuationApplication
from vibeweights.serial_persistent_learning import (LearningApplication,plan_learning,commit_learning,
    schedule_for,recover_one,HEAD,STEPS,JOURNAL,STEP)
from probe_graph_serial_persistent_revision import PINS,COMPARISON,load
from probe_graph_serial_persistent_runtime import EVENTS
from probe_graph_serial_persistent_retention import read_cohorts
from probe_graph_serial_perception_runtime import CURRENT_PINS,AUTH,PER,FULL_CAP
from probe_graph_serial_selection_readback import dbpin,require,refusal
from probe_graph_serial_opportunity import verifier

COHORT="e6e13bc4fedf55bfe497f37024e634210e0cf3278f5baddef0f05b7831df91aa"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("source","opportunities","request_evidence","models","cohorts","migrated","comparison","revision",
              "fresh","retention","continuation","continuation_summary","output"):
        p.add_argument("--"+n,type=Path,required=True)
    for n in ("key","arm","continuation-pin","checkpoint-pin"):p.add_argument("--"+n,required=True)
    a=p.parse_args();torch.set_num_threads(2)
    key,arm=a.key,a.arm;session=key.rsplit("-archive-",1)[0];checkpoint,_=CURRENT_PINS[key]
    fresh,pins=read_cohorts(a.fresh)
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
            "learning exact actual dev208 proof")
    aggregate=load(a.continuation_summary,"report.json")
    require(aggregate["contract"]=="persistent-continuation-probe-v1" and aggregate["status"]=="COMPLETED"
            and aggregate["continuation_pass"] and aggregate["arms"]==8 and aggregate["gates_passed"]==152
            and aggregate["committed_native_episodes"]==16 and aggregate["aborted_native_attempts"]==8
            and aggregate["prior_replayed"]==896 and not aggregate["learning_authorized"]
            and len(aggregate["results"])==8 and len({(r["source"],r["arm"]) for r in aggregate["results"]})==8
            and all(r["continuation_pass"] and len(r["gates"])==19 and all(r["gates"].values()) for r in aggregate["results"])
            and [r for r in aggregate["results"] if (r["source"],r["arm"])==(key,arm)]==[prior_report],
            "learning exact completed eight-arm continuation evidence")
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
    a.output.mkdir(parents=True,exist_ok=False)
    original=Cooperation(a.opportunities/f"{key}.sqlite");audit=Cooperation(a.migrated/f"{key}-{arm}.sqlite")
    baseline=Cooperation(a.continuation/"live.sqlite")
    livepath=a.output/"live.sqlite";live=Cooperation(livepath);app=None
    try:
        frozen=tuple(map(dbpin,(original,audit,baseline)))
        prior=ContinuationApplication.restore(baseline,original,audit,session,checkpoint,**opts)
        require(prior.resources()["resident_bytes"]==0 and prior._boundary==prior_report["boundary"],
                "learning actual cold continuation")
        baseline.db.backup(live.db)
        # Repeated actual diagnostic cases, chosen by preregistered first
        # family occurrence, not by inspecting model performance.
        selected=[next(r for r in fresh[phase] if r["family"]==f)
                  for phase,f in (("before","23"),("after","23"),("after","21"),("after","22"),("after","23"),("after","opaque"))]
        # Third new-family case is held from the other phase but repeated
        # from dev207; choose a different payload from both practice cases.
        selected[4]=next(r for r in fresh["after"] if r["family"]=="23" and r["payload"]!=selected[1]["payload"])
        planned=[{"episode":f"dev209-{i}","payload":r["payload"],"learn":i<2,"seed":209100+i} for i,r in enumerate(selected)]
        schedule=schedule_for(planned)
        verifier_pin=_hash(["dev209-independent-diagnostic-verifier",_hash(selected)])
        mapping={x["episode"]:r for x,r in zip(planned,selected)}
        def score(ep,payload):
            row=mapping[ep];require(row["payload"]==payload,"learning diagnostic payload binding")
            return verifier(row)
        e=plan_learning(prior,expected_checkpoint_sha256=a.checkpoint_pin,
                authority_sha256=_hash(["dev209-research-learning-host",key,arm,a.checkpoint_pin,_hash(schedule)]),
                verifier_sha256=verifier_pin,oracle_id="persistent209",schedule=schedule)
        pin=_hash(e);before=dbpin(live)
        wrong=refusal(lambda:commit_learning(live,prior,e,expected_learning_sha256="0"*64),"explicit event pin")
        require(dbpin(live)==before,"learning denied grant unchanged")
        committed=commit_learning(live,prior,e,expected_learning_sha256=pin);genesis=committed["checkpoint_sha256"]
        ropts=dict(expected_learning_sha256=pin,verifier_sha256=verifier_pin,verifier=score)
        def restore(cp):return LearningApplication.restore(live,prior,expected_checkpoint_sha256=cp,**ropts)
        def recover(cp,ep,payload):
            return recover_one(live,prior,expected_previous_checkpoint_sha256=cp,intended_episode=ep,
                               intended_payload_sha256=_hash(payload),**ropts)
        app=restore(genesis)
        cold=app.resources()["resident_bytes"]==0
        unprepared=refusal(lambda:app.run("dev209-0",selected[0]["payload"],learn=True),"explicit preparation required")
        require(app.prepare()["resident_bytes"]==792212,"learning full native material")
        base=app._bases.copy();initial=app._current.copy()
        wrong_mode=refusal(lambda:app.run("dev209-0",selected[0]["payload"],learn=False),"exact scheduled episode")
        wrong_payload=refusal(lambda:app.run("dev209-0",selected[1]["payload"],learn=True),"exact scheduled episode")
        # Actual native attempt; all episode/workspace/head/checkpoint writes
        # must rollback at the final CAS. No in-memory head mutation survives.
        live.db.execute("CREATE TRIGGER dev209_abort BEFORE UPDATE ON "+HEAD+
                        " BEGIN SELECT RAISE(ABORT,'dev209 injected head checkpoint abort'); END")
        live.db.commit();triggered=dbpin(live)
        try:app.run("dev209-0",selected[0]["payload"],learn=True)
        except sqlite3.IntegrityError as exc:
            require("dev209 injected head checkpoint abort" in str(exc),"learning exact injected rollback")
        else:raise AssertionError("learning injection not exercised")
        rollback=(dbpin(live)==triggered and app.checkpoint()==genesis and app._current==initial
                  and app._pop._learning_heads==initial)
        require(rollback,"learning atomic rollback")
        live.db.execute("DROP TRIGGER dev209_abort");live.db.commit()
        first=app.run("dev209-0",selected[0]["payload"],learn=True)
        require(app._boundary["head_updates"]>0,"learning actual first update")
        first_heads=app._current.copy()
        # Record actual learning receipts, never rewrite them into frozen receipts.
        records=[{"episode":first["receipt"]["episode"],"receipt_sha256":first["receipt_sha256"],
                  "updates":first["receipt"]["updates"],"released":first["receipt"]["released"],
                  "expected":selected[0]["expected"],"family":selected[0]["family"],
                  "actual":first["receipt"]["serial_causal"]["actual"]}]
        require(app.release()["resident_bytes"]==0,"learning release before restart")
        live.close();live=Cooperation(livepath)
        stale=refusal(lambda:restore(genesis),"stale checkpoint")
        wrong_recovery=refusal(lambda:recover(genesis,"wrong",selected[0]["payload"]),"exact one intended episode")
        before_recover=dbpin(live)
        recovered=recover(genesis,"dev209-0",selected[0]["payload"])
        recovery=(recovered["checkpoint_sha256"]==first["checkpoint_sha256"] and recovered["receipt_sha256"]==first["receipt_sha256"]
                  and not recovered["rerun"] and recovered["native_allocations"]==0 and dbpin(live)==before_recover)
        app=restore(recovered["checkpoint_sha256"])
        restart=app.resources()["resident_bytes"]==0 and app._current==first_heads and app.prepare()["resident_bytes"]==792212
        held_heads=None
        for i in range(1,len(planned)):
            r=selected[i];result=app.run(planned[i]["episode"],r["payload"],learn=planned[i]["learn"])
            rr=result["receipt"]
            records.append({"episode":rr["episode"],"receipt_sha256":result["receipt_sha256"],"updates":rr["updates"],
                            "released":rr["released"],"expected":r["expected"],"family":r["family"],
                            "actual":rr["serial_causal"]["actual"],"members":rr["members"]})
            if i==1:held_heads=app._current.copy()
            else:require(app._current==held_heads and not rr["updates"],"learning held phase frozen")
        final=app.checkpoint()
        exhausted=refusal(lambda:app.run("dev209-extra",selected[0]["payload"],learn=True),"exhausted schedule")
        require(app.release()["resident_bytes"]==0,"learning final release")
        live.close();live=Cooperation(livepath);app=restore(final)
        learned_change=any(app._current[k][0]!=initial[k][0] and app._current[k][1]>initial[k][1] for k in initial if k[0]=="learned")
        frozen_old=all(app._current[k]==initial[k] for k in initial if k[0]!="learned") and app._bases==base
        steps=live.db.execute("SELECT record,sha FROM "+STEPS+" ORDER BY rowid").fetchall()
        step_rows=[json.loads(raw) for raw,sha in steps]
        lineage=all(row["contract"]==STEP and row["owner"]=="learned" and row["base_origin"] in ("neutral","independent-audit")
                    and _hash(row)==sha for row,(_,sha) in zip(step_rows,steps))
        lineage=lineage and len(steps)==app._boundary["head_updates"] and len(steps)>0
        prior_receipts=baseline.db.execute("SELECT episode,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid",(session,)).fetchall()
        # The full baseline guard is checked on each replay. All 1004 prior
        # row identities are covered without re-running historical networks.
        old_replay=all(app.replay(ep)["receipt_sha256"]==sha for ep,sha in (prior_receipts[0],prior_receipts[-1]))
        new_replay=all(app.replay(r["episode"])["receipt_sha256"]==r["receipt_sha256"] for r in records)
        multi=refusal(lambda:recover(genesis,"dev209-0",selected[0]["payload"]),"exact one intended episode")
        require(tuple(map(dbpin,(original,audit,baseline)))==frozen,"learning immutable measured sources")
        gates={"explicit_grant":wrong,"cold":cold,"unprepared_refused":unprepared,"wrong_mode_refused":wrong_mode,
               "wrong_payload_refused":wrong_payload,"rollback":rollback,"stale_refused":stale,"wrong_intent_refused":wrong_recovery,
               "one_commit_recovery":recovery,"restart_heads_exact":restart,"actual_weight_change":learned_change,
               "old_heads_exact":frozen_old,"distinct_lineage":lineage,"held_heads_frozen":app._current==held_heads,
               "prior_replay":old_replay,"new_replay":new_replay,"multi_recovery_refused":multi,"exhausted":exhausted,
               "actual_six":app._boundary["new_episodes"]==6 and app._boundary["learning_episodes"]==2,
               "diagnostic_correct":all(r["released"]==([r["expected"]] if r["expected"] is not None else None) for r in records),
               "cold_final":app.resources()["resident_bytes"]==0,"atomic_checkpoints":live.db.execute("SELECT COUNT(*) FROM "+JOURNAL).fetchone()[0]==7,
               "prior_1004_immutable":len(prior_receipts)==1004 and tuple(map(dbpin,(original,audit,baseline)))==frozen}
        report={"contract":"persistent-online-learning-probe-arm-v1","status":"COMPLETED","source":key,"arm":arm,
                "learning":e,"learning_sha256":pin,"genesis_checkpoint":genesis,"final_checkpoint":final,
                "boundary":app._boundary,"records":records,"steps":step_rows,"gates":gates,"learning_pass":all(gates.values()),
                "committed_native_episodes":6,"aborted_native_attempts":1,"learning_episodes":2,"head_updates":len(steps),
                "fresh_scientific_holdout_pass":False,"material_training_authorized":False}
        _write(a.output/"report.json",report);print(json.dumps(report,indent=2))
    finally:
        if app is not None:app._release_material()
        for h in (live,original,audit,baseline):h.close()

if __name__=="__main__":main()
