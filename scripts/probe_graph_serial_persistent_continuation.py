"""dev208: extend the actual exhausted dev207 journals, atomically checkpoint.

Repeated diagnostic cases, not a new competence study. An injected abort
executes native work but commits no episode or workspace; count separately.
"""
import argparse
import json
import sqlite3
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_persistent_runtime import PersistentSerialApplication,execution_grant
from vibeweights.serial_persistent_continuation import (ContinuationApplication,plan_rollover,
    commit_rollover,recover_one,HEAD,JOURNAL)
from probe_graph_serial_persistent_revision import PINS,COMPARISON,load
from probe_graph_serial_persistent_runtime import EVENTS
from probe_graph_serial_persistent_retention import read_cohorts,record,PHASES
from probe_graph_serial_perception_runtime import CURRENT_PINS,AUTH,PER,FULL_CAP
from probe_graph_serial_selection_readback import dbpin,require,refusal
from probe_graph_serial_opportunity import verifier

COHORT="e6e13bc4fedf55bfe497f37024e634210e0cf3278f5baddef0f05b7831df91aa"
CHECKPOINTS={
"paired-redundant-archive-a":{"clone-trained":"42a2b075c9fe64c40cc2df17bda6b4c2c1530559eed00b665d10d94ccb9609b7","mutation-trained":"99a459c1939bb84f58037948f2e215363f0b45846c3c207ab798483bf8e3744d"},
"paired-redundant-archive-b":{"clone-trained":"5f17db8052284cd2365143b77db72fcbf4ad3a67e3332b1c785ea486e88aa9ae","mutation-trained":"49429371940cbcaaf0359cb8c21449e0cc497d679da8132b2f7d3355ecf511d8"},
"swapped-redundant-archive-a":{"clone-trained":"778343008050c62f25ac647cd642bf212b3a9bf337de779a3a740d82964db3f2","mutation-trained":"d19ccce87fb3ebaa625abae6d5005aca0c23d75cd484a61221475d84fde3dce1"},
"swapped-redundant-archive-b":{"clone-trained":"3d8ccb2c7b434dcc94f3ba2a24e278d593c29ffb188009f4aea0c3c630875ed3","mutation-trained":"70f5c7a7f164cdfbd3329a6af4ff1c210dc7426374ba4b598418784265fcd37e"}}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("source","opportunities","request_evidence","models","cohorts","migrated","comparison","revision",
              "fresh","retention","measured","output"):
        p.add_argument("--"+n,type=Path,required=True)
    p.add_argument("--key",required=True);p.add_argument("--arm",required=True)
    a=p.parse_args();torch.set_num_threads(2)
    key,arm=a.key,a.arm;session=key.rsplit("-archive-",1)[0];checkpoint,_=CURRENT_PINS[key]
    fresh,pins=read_cohorts(a.fresh)
    summary=load(a.retention,"report.json");prior=load(a.measured,"report.json");rows=load(a.measured,"records.json")
    require(summary["measurement_pass"] and summary["retention_pass"] and summary["new_native_episodes"]==896
            and summary["cohort_sha256"]==pins["cohorts_sha256"]==COHORT
            and summary["results"][key][arm]==prior and prior["retention_pass"]
            and prior["checkpoints"]["after"]==CHECKPOINTS[key][arm] and prior["records_sha256"]==_hash(rows)
            and prior["event_sha256"]==EVENTS[key][arm] and prior["boundary"]["new_episodes"]==112,
            "continuation exact actual dev207 evidence")
    revision=load(a.revision,"report.json");source=revision["results"][key][arm]
    trans=load(a.revision,f"{key}-{arm}-event.json")
    require(trans["sha256"]==source["event_sha256"]==prior["event_sha256"] and source["plan_sha256"]==PINS[key][arm],
            "continuation exact original event")
    old_grant=prior["execution_grant"]
    require(_hash(old_grant)==prior["execution_grant_sha256"],"continuation exact prior grant")
    new_grant=execution_grant(trans,authority_sha256=_hash(["dev208-research-continuation",key,arm,prior["checkpoints"]["after"]]),
                              verifier_sha256=_hash(["dev208-diagnostic-verifier",COHORT]),
                              oracle_id="persistent208",max_new_episodes=2)
    comparison=load(a.comparison,"report.json")
    require(_hash(comparison)==COMPARISON,"continuation comparison pin")
    opts=dict(expected_event_sha256=source["event_sha256"],expected_plan_sha256=source["plan_sha256"],
              expected_grant_sha256=source["grant_sha256"],weight_budget_bytes=FULL_CAP,
              authorization_sha256=AUTH[key],source_key=key,arm=arm,audit_session="assimilation203",
              comparison=comparison,comparison_sha256=COMPARISON,migrated=load(a.migrated,"report.json"),
              records=load(a.migrated,"records.json"),practice=load(a.cohorts,"practice.json"),held=load(a.cohorts,"held.json"),
              evaluation=load(a.request_evidence,"report.json"),execution=load(a.models/key,"request-execution.json"),
              material_root=(a.source/"serial-admission").resolve(),child_root=a.models/key/arm.split("-")[0]/"trained",
              episode_budget=PER,verifier=lambda row,value:verifier(row)(value))
    def options(g):
        return {**opts,"grant":g,"execution_grant_sha256":_hash(g),"oracle_id":g["oracle_id"],"verifier_sha256":g["verifier_sha256"]}
    a.output.mkdir(parents=True,exist_ok=False)
    original=Cooperation(a.opportunities/f"{key}.sqlite");audit=Cooperation(a.migrated/f"{key}-{arm}.sqlite")
    measured=Cooperation(a.measured/"live.sqlite")
    livepath=a.output/"live.sqlite";live=Cooperation(livepath);app=None
    try:
        frozen=tuple(map(dbpin,(original,audit,measured)))
        measured.db.backup(live.db)
        oldcp=prior["checkpoints"]["after"]
        def old_restore():
            return PersistentSerialApplication.restore(live,original,audit,session,checkpoint,
                       expected_checkpoint_sha256=oldcp,**options(old_grant))
        old=old_restore()
        require(old.resources()["resident_bytes"]==0 and old._boundary==prior["boundary"],"continuation actual cold source")
        event=plan_rollover(old,oldcp,new_grant);pin=_hash(event);before=dbpin(live)
        wrong=refusal(lambda:commit_rollover(old,oldcp,new_grant,expected_continuation_sha256="0"*64),"explicit event pin")
        require(dbpin(live)==before,"continuation rejected rollover unchanged")
        result=commit_rollover(old,oldcp,new_grant,expected_continuation_sha256=pin);genesis=result["checkpoint_sha256"]
        require(result["event"]==event and result["sha256"]==pin,"continuation exact committed event")
        old_refused=refusal(old_restore,"exact original history prefix")
        second=refusal(lambda:commit_rollover(old,oldcp,new_grant,expected_continuation_sha256=pin),"exact original history prefix")
        newopts={**options(new_grant),"expected_continuation_sha256":pin}
        def restore(cp):
            return ContinuationApplication.restore(live,original,audit,session,checkpoint,expected_checkpoint_sha256=cp,**newopts)
        def recover(cp,ep,payload):
            return recover_one(live,original,audit,session,checkpoint,expected_previous_checkpoint_sha256=cp,
                               intended_episode=ep,intended_payload_sha256=_hash(payload),**newopts)
        app=restore(genesis)
        require(app.resources()["resident_bytes"]==0 and app.prepare()["resident_bytes"]==792212,
                "continuation cold full material")
        base_pin=app._boundary["head_bases_sha256"]
        require(base_pin==prior["head_bases_sha256"],"continuation exact inherited heads")
        chosen=[next(r for r in fresh["after"] if r["family"]==f) for f in ("23","21")]
        first=chosen[0];ep="dev208-0"
        # Inject a failure after native workspace and episode inserts and after
        # new checkpoint row insertion, but before updating the atomic head.
        live.db.execute("CREATE TRIGGER dev208_abort BEFORE UPDATE ON "+HEAD+
                        " BEGIN SELECT RAISE(ABORT,'dev208 injected checkpoint abort'); END")
        live.db.commit();triggered=dbpin(live)
        try:
            app.run(ep,first["payload"],verifier(first),seed=208100)
        except sqlite3.IntegrityError as exc:
            require("dev208 injected checkpoint abort" in str(exc),"continuation exact injected failure")
        else:raise AssertionError("continuation injection not exercised")
        rollback=dbpin(live)==triggered and app.checkpoint()==genesis
        require(rollback,"continuation atomic rollback")
        live.db.execute("DROP TRIGGER dev208_abort");live.db.commit()
        first_result=app.run(ep,first["payload"],verifier(first),seed=208100)
        # Simulate lost external acknowledgment: external anchor is genesis.
        first_rec=record(first,first_result)
        require(app.release()["resident_bytes"]==0,"continuation release before recovery")
        live.close();live=Cooperation(livepath)
        stale=refusal(lambda:restore(genesis),"stale checkpoint")
        wrong_intent=refusal(lambda:recover(genesis,"wrong-episode",first["payload"]),"exact one intended episode")
        before_recover=dbpin(live)
        recovered=recover(genesis,ep,first["payload"])
        recovery=(recovered["checkpoint_sha256"]==first_result["checkpoint_sha256"] and
                  recovered["receipt_sha256"]==first_result["receipt_sha256"] and recovered["native_allocations"]==0
                  and recovered["rerun"] is False and dbpin(live)==before_recover)
        app=restore(recovered["checkpoint_sha256"])
        replay=app.replay(ep)["receipt_sha256"]==first_result["receipt_sha256"]
        require(app.resources()["resident_bytes"]==0 and app.prepare()["resident_bytes"]==792212,
                "continuation cold recovery preparation")
        second_result=app.run("dev208-1",chosen[1]["payload"],verifier(chosen[1]),seed=208101)
        recs=[first_rec,record(chosen[1],second_result)]
        final=app.checkpoint()
        exhausted=refusal(lambda:app.run("dev208-2",first["payload"],verifier(first)),"exhausted grant")
        require(app.release()["resident_bytes"]==0,"continuation release final")
        live.close();live=Cooperation(livepath);app=restore(final)
        old_replay=all(app.replay(r["episode"])["receipt_sha256"]==r["receipt_sha256"]
                       for phase in PHASES for r in rows[phase])
        original_replay=True
        for ep0,sha in original.db.execute("SELECT episode,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid LIMIT 1",(session,)):
            original_replay=app.replay(ep0)["receipt_sha256"]==sha
        final_replay=all(app.replay(r["episode"])["receipt_sha256"]==r["receipt_sha256"] for r in recs)
        multi=refusal(lambda:recover(genesis,"dev208-0",first["payload"]),"exact one intended episode")
        gates={"explicit_grant":wrong,"old_grant_refused":old_refused,"second_rollover_refused":second,
               "rollback":rollback,"stale_refused":stale,"wrong_intent_refused":wrong_intent,"recovery":recovery,
               "recovered_replay":replay,"exhausted":exhausted,"all_112_prior_replayed":old_replay,
               "original_replay":original_replay,"new_replay":final_replay,"multi_step_recovery_refused":multi,
               "head_bases_exact":app._boundary["head_bases_sha256"]==base_pin,
               "same_session_114":app._boundary["new_episodes"]==114 and app._boundary["historical_episodes"]==890,
               "source_audit_measured_immutable":tuple(map(dbpin,(original,audit,measured)))==frozen,
               "diagnostic_correct":all(r["released"]==[r["expected"]] for r in recs),
               "cold_final":app.resources()["resident_bytes"]==0,
               "atomic_checkpoints":live.db.execute("SELECT COUNT(*) FROM "+JOURNAL).fetchone()[0]==3}
        report={"contract":"persistent-continuation-probe-arm-v1","status":"COMPLETED","source":key,"arm":arm,
                "continuation":event,"continuation_sha256":pin,"genesis_checkpoint":genesis,"final_checkpoint":final,
                "boundary":app._boundary,"records":recs,"gates":gates,"continuation_pass":all(gates.values()),
                "committed_native_episodes":2,"aborted_native_attempts":1,"prior_episodes":112,"learning_authorized":False}
        _write(a.output/"report.json",report);print(json.dumps(report,indent=2))
    finally:
        if app is not None:app._release_material()
        for h in (live,original,audit,measured):h.close()

if __name__=="__main__":main()
