"""Actual frozen persistent native lifecycle on eight measured dev205 transitions.

Graph diagnostic cases repeat dev203 held cases deliberately; this is NOT a
fresh scientific holdout. The next dev207 cohort must be structurally disjoint.
"""
import argparse
import json
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash, _write
from vibeweights.serial_persistent_assimilation import TRAINED
from vibeweights.serial_persistent_runtime import PersistentSerialApplication, execution_grant
from vibeweights.social_revisions import history
from vibeweights.serial_perception_migration import encode
from probe_graph_serial_persistent_revision import PINS, COMPARISON, load
from probe_graph_serial_perception_runtime import CURRENT_PINS, AUTH, PER, FULL_CAP
from probe_graph_serial_selection_readback import dbpin, refusal, require
from probe_graph_serial_opportunity import verifier

EVENTS={
"paired-redundant-archive-a":{"clone-trained":"bc206a02109b25e605a23c45f2e5ebb2625bf4ca6e03021eb2c805f4b732c7fa","mutation-trained":"27240576721cd5861026d56d353a33780072fd852f7eb08c137405f031d1fb55"},
"paired-redundant-archive-b":{"clone-trained":"dbcbde055ba16af1e81877bb9ba959ff0c825ce7059a82fe943cb88a3bed09e2","mutation-trained":"48f2696c76f2fee37ac3625b17ac7873c2bdd422a49fcb53347c82bc28455de5"},
"swapped-redundant-archive-a":{"clone-trained":"63cb960de2664b2f29c2f3d718c901722e2f93d4f6ec6c2cf63d96dc62861865","mutation-trained":"2fb0a75d7980150db0665ef5f463521675e8b8ac3e11256259ca7edf6ec336c7"},
"swapped-redundant-archive-b":{"clone-trained":"71d2c8749df6db8f60314a0a456e0a2facd84023d6a1b13201b2b39f48471656","mutation-trained":"fc2b5503d6e7e628ca84bc26ecd9bf1cc2680928500f50e811d4055fad2e58e0"}}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("source","opportunities","request_evidence","models","cohorts","migrated","comparison","revision","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    a=parser.parse_args()
    torch.set_num_threads(2)
    comparison=load(a.comparison,"report.json")
    migrated=load(a.migrated,"report.json")
    records=load(a.migrated,"records.json")
    practice=load(a.cohorts,"practice.json")
    held=load(a.cohorts,"held.json")
    evaluation=load(a.request_evidence,"report.json")
    revision=load(a.revision,"report.json")
    require(revision["revision_pass"] and not revision["execution_authorized"]
            and {k:{arm:v["event_sha256"] for arm,v in arms.items()} for k,arms in revision["results"].items()}==EVENTS
            and _hash(comparison)==COMPARISON,"persistent runtime exact dev205 measured transition pins")
    cases=[next(r for r in held if r["family"]==f) for f in ("21","22","23","opaque")]
    out=a.output.resolve()
    out.mkdir(parents=True,exist_ok=False)
    results,gates={},{}
    for key,(checkpoint,_) in sorted(CURRENT_PINS.items()):
        session=key.rsplit("-archive-",1)[0]
        original=Cooperation(a.opportunities/f"{key}.sqlite")
        try:
            original_pin=dbpin(original)
            results[key],gates[key]={},{}
            for arm in TRAINED:
                print("persistent runtime",key,arm,flush=True)
                audit=Cooperation(a.migrated/f"{key}-{arm}.sqlite")
                measured=Cooperation(a.revision/f"{key}-{arm}.sqlite")
                livepath=out/f"{key}-{arm}.sqlite"
                live=Cooperation(livepath)
                app=None
                try:
                    measured.db.backup(live.db)
                    audit_pin,measured_pin=dbpin(audit),dbpin(measured)
                    source=revision["results"][key][arm]
                    trans=load(a.revision,f"{key}-{arm}-event.json")
                    require(trans["sha256"]==EVENTS[key][arm] and source["plan_sha256"]==PINS[key][arm],
                            "persistent runtime exact measured event")
                    verifier_pin=_hash("dev206-independent-graph-verifier")
                    grant=execution_grant(trans,authority_sha256=_hash(["dev206-research-host",key,arm]),
                                          verifier_sha256=verifier_pin,oracle_id="persistent206",max_new_episodes=4)
                    opts=dict(expected_event_sha256=source["event_sha256"],expected_plan_sha256=source["plan_sha256"],
                              expected_grant_sha256=source["grant_sha256"],grant=grant,execution_grant_sha256=_hash(grant),
                              oracle_id="persistent206",verifier_sha256=verifier_pin,weight_budget_bytes=FULL_CAP,
                              authorization_sha256=AUTH[key],source_key=key,arm=arm,audit_session="assimilation203",
                              comparison=comparison,comparison_sha256=COMPARISON,migrated=migrated,records=records,
                              practice=practice,held=held,evaluation=evaluation,
                              execution=load(a.models/key,"request-execution.json"),
                              material_root=(a.source/"serial-admission").resolve(),
                              child_root=a.models/key/arm.split("-")[0]/"trained",episode_budget=PER,
                              verifier=lambda row,value:verifier(row)(value))
                    def create(**changes):
                        return PersistentSerialApplication(live,original,audit,session,checkpoint,**{**opts,**changes})
                    def restore(pin,**changes):
                        return PersistentSerialApplication.restore(live,original,audit,session,checkpoint,
                                    expected_checkpoint_sha256=pin,**{**opts,**changes})
                    before=dbpin(live)
                    bad_grant=refusal(lambda:create(execution_grant_sha256="0"*64),"separate execution grant pin")
                    cap=refusal(lambda:create(weight_budget_bytes=792211),"projected full weight cap")
                    require(dbpin(live)==before,"persistent runtime denied allocation changed store")
                    app=create()
                    cold=app.resources()["resident_bytes"]==0
                    unprepared=refusal(lambda:app.run("unsafe",cases[0]["payload"],verifier(cases[0])),
                                        "explicit preparation required")
                    require(app.prepare()["resident_bytes"]==792212,"persistent runtime actual prepare")
                    bases=app._pop._bases.copy()
                    raw=refusal(lambda:app._pop.run(session,"unsafe",encode(app._pop._registry,cases[0]["payload"]),
                        cases[0]["payload"],verifier(cases[0]),oracle_id="persistent206",learn=False,member_budget=5,
                        serial_budget=PER),"explicit frozen execution")
                    unknown=refusal(lambda:app.run("unknown",[76,206001],lambda v:(False,0.)),"unknown symbol")
                    recs=[]
                    for i,row in enumerate(cases[:2]):
                        recs.append(app.run(f"dev206-{i}",row["payload"],verifier(row),seed=206100+i))
                    cp1=app.checkpoint()
                    require(app.release()["resident_bytes"]==0,"persistent runtime release before restart")
                    live.close()
                    live=Cooperation(livepath)
                    app=restore(cp1)
                    restarted=app.resources()["resident_bytes"]==0 and app.prepare()["resident_bytes"]==792212
                    require(app._pop._bases==bases,"persistent runtime exact restored head bases")
                    # Replay both old revision types from the original history, and a new receipt.
                    for old_ep, in original.db.execute("SELECT episode FROM social_episodes_v1 WHERE session=? ORDER BY rowid LIMIT 1",(session,)):
                        old_replay=app.replay(old_ep)
                        require(old_replay["receipt_sha256"]==original.db.execute(
                            "SELECT receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",(session,old_ep)).fetchone()[0],
                            "persistent runtime old replay")
                    old_ep=original.db.execute("SELECT episode FROM social_episodes_v1 WHERE session=? ORDER BY rowid DESC LIMIT 1",(session,)).fetchone()[0]
                    require(app.replay(old_ep)["receipt_sha256"]==original.db.execute(
                        "SELECT receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",(session,old_ep)).fetchone()[0],
                        "persistent runtime last old replay")
                    replay=app.replay("dev206-0")["receipt_sha256"]==recs[0]["receipt_sha256"]
                    for i,row in enumerate(cases[2:],2):
                        recs.append(app.run(f"dev206-{i}",row["payload"],verifier(row),seed=206100+i))
                    exhausted=refusal(lambda:app.run("exhausted",cases[0]["payload"],verifier(cases[0])),"exhausted episode boundary")
                    cp2=app.checkpoint()
                    require(app.release()["resident_bytes"]==0,"persistent runtime release after evaluation")
                    stale=refusal(lambda:restore(cp1),"stale checkpoint")
                    bypass=refusal(create,"existing journal requires checkpoint restore")
                    app=restore(cp2)
                    final_cold=app.resources()["resident_bytes"]==0 and app._boundary["new_episodes"]==4
                    correct=all(x["receipt"]["released"]==([row["expected"]] if row["expected"] is not None else None)
                                for row,x in zip(cases,recs))
                    natural=recs[2]["receipt"]["self_activated"]==["learned"] and recs[2]["receipt"]["serial_causal"]["participation_credit"]["learned"]==1.
                    no_updates=all(not x["receipt"]["updates"] and not x["receipt"]["shot_ids"] for x in recs)
                    gates[key][arm]={"grant_refused":bad_grant,"cap_refused":cap,"cold":cold,
                        "unprepared_refused":unprepared,"raw_refused":raw,"unknown_refused":unknown,
                        "restart":restarted,"historical_replay":replay,"exhaustion":exhausted,"stale_refused":stale,
                        "bypass_refused":bypass,"final_cold":final_cold,"head_bases_exact":app._bases==bases,
                        "no_learning":no_updates,"diagnostic_correct":correct,"new_owner_natural_causal":natural,
                        "source_audit_transition_immutable":dbpin(original)==original_pin and dbpin(audit)==audit_pin and dbpin(measured)==measured_pin}
                    results[key][arm]={"event_sha256":source["event_sha256"],"execution_grant":grant,
                        "execution_grant_sha256":_hash(grant),"checkpoint_before_restart":cp1,"checkpoint_after_restart":cp2,
                        "boundary":app._boundary,"records":[{"episode":x["receipt"]["episode"],"receipt_sha256":x["receipt_sha256"],
                        "family":row["family"],"members":x["receipt"]["members"],"released":x["receipt"]["released"],
                        "work":x["receipt"]["serial_causal"]["actual"]} for row,x in zip(cases,recs)]}
                    _write(out/f"{key}-{arm}-runtime.json",results[key][arm])
                finally:
                    if app is not None:
                        app._release_material()
                    live.close()
                    measured.close()
                    audit.close()
        finally:
            original.close()
    report={"contract":"serial-persistent-runtime-probe-v1","status":"COMPLETED","sources":4,"arms":2,
            "new_native_episodes":32,"cohort_kind":"repeated-dev203-held-diagnostic-not-fresh-science",
            "diagnostic_cases_sha256":_hash(cases),"results":results,"gates":gates,
            "runtime_pass":all(all(all(g.values()) for g in arms.values()) for arms in gates.values()),
            "fresh_scientific_holdout_pass":False,"learning_authorized":False}
    _write(out/"report.json",report)
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
