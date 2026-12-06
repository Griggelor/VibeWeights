"""Actual dev204 proof-bound atomic revision, historical prefix and cold readback."""
import argparse
import json
from pathlib import Path

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash, _write
from vibeweights.serial_persistent_assimilation import TRAINED
from vibeweights.serial_persistent_revision import commit_expansion, read_transition, grant_for, PERSISTENT_POLICY
from vibeweights.social_revisions import history, historical
from vibeweights.managed_serial_application import _episode
from vibeweights.social_selection import residency_snapshot
from vibeweights.serial_local_variation import _context
from probe_graph_serial_perception_runtime import CURRENT_PINS, AUTH, PER, FULL_CAP
from probe_graph_serial_selection_readback import dbpin, refusal, require
from probe_graph_serial_opportunity import verifier

PINS={
"paired-redundant-archive-a": {"clone-trained":"bd347353ba15285c51d75eb99d76660b379a218617b8c75674538e6f7ab3f705","mutation-trained":"d3c0ab1487911f7482df6959a9a7cfb68217072ab7460a4517f261ec2c3bf04a"},
"paired-redundant-archive-b": {"clone-trained":"fc2ba8c5ddab9e35b0bb0001d51b29a337ee9ea9b75af350c3f73b1e9292278a","mutation-trained":"388ad505b24665d2567cc51d866e0f29212d54c78d2c46a82df7f811d1e4eae4"},
"swapped-redundant-archive-a": {"clone-trained":"e0abaa779286e723f3f5ed18ea46e694da49cc72defbc7e73a7afc9181cdcb94","mutation-trained":"dd641f54333727109daf3b4dc40664c2b7593f4eb2ea11b51eef18582f0a9cdc"},
"swapped-redundant-archive-b": {"clone-trained":"a2252b236bbef963b26d79a316bd5d0eec6d841c41566dd1e8eacd2311c9fd82","mutation-trained":"bf4e2c10b9ce20f47d4d004c9b2559d3aca5d8f2a7cc89d40b339163a72bebc9"}}
COMPARISON="7f0d9a9e0842372ec8b124f0ff29a7f6084061b28624981ce81d43fdbd158838"

def load(root,name):
    return json.loads((root/name).read_text())

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("source","opportunities","request_evidence","models","cohorts","migrated","comparison","preflight","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    a=parser.parse_args()
    comparison=load(a.comparison,"report.json")
    migrated=load(a.migrated,"report.json")
    records=load(a.migrated,"records.json")
    practice=load(a.cohorts,"practice.json")
    held=load(a.cohorts,"held.json")
    evaluation=load(a.request_evidence,"report.json")
    preflight=load(a.preflight,"report.json")
    require(_hash(comparison)==COMPARISON and preflight["preflight_pass"]
            and preflight["comparison_sha256"]==COMPARISON and not preflight["admitted"]
            and {k:{arm:v["sha256"] for arm,v in arms.items()} for k,arms in preflight["results"].items()}==PINS,
            "persistent revision exact actual dev204 proof")
    out=a.output.resolve()
    out.mkdir(parents=True,exist_ok=False)
    results,gates={},{}
    for key,(checkpoint,_) in sorted(CURRENT_PINS.items()):
        session=key.rsplit("-archive-",1)[0]
        original=Cooperation(a.opportunities/f"{key}.sqlite")
        try:
            original_pin=dbpin(original)
            old=history(original.db,session)
            results[key],gates[key]={},{}
            for arm in TRAINED:
                print("persistent revision",key,arm,flush=True)
                audit=Cooperation(a.migrated/f"{key}-{arm}.sqlite")
                livepath=out/f"{key}-{arm}.sqlite"
                live=Cooperation(livepath)
                try:
                    original.db.backup(live.db)
                    audit_pin=dbpin(audit)
                    plan=load(a.preflight,f"{key}-{arm}-plan.json")
                    pin=PINS[key][arm]
                    require(_hash(plan)==pin,"persistent revision plan exact")
                    grant=grant_for(plan,authority_sha256=_hash(["dev205-explicit-research-host",key,arm]),
                                    verifier_sha256=_hash("dev205-independent-graph-verifier"))
                    gpin=_hash(grant)
                    opts=dict(authorization_sha256=AUTH[key],source_key=key,arm=arm,audit_session="assimilation203",
                              comparison=comparison,comparison_sha256=COMPARISON,migrated=migrated,records=records,
                              practice=practice,held=held,evaluation=evaluation,
                              execution=load(a.models/key,"request-execution.json"),
                              material_root=(a.source/"serial-admission").resolve(),
                              child_root=a.models/key/arm.split("-")[0]/"trained",weight_budget_bytes=FULL_CAP,
                              episode_budget=PER,verifier=lambda row,value:verifier(row)(value))
                    def commit(**changes):
                        return commit_expansion(live,audit,session,checkpoint,**{**opts,
                            "expected_plan_sha256":pin,"grant":grant,"expected_grant_sha256":gpin,**changes})
                    before=dbpin(live)
                    bad_grant=refusal(lambda:commit(expected_grant_sha256="0"*64),"explicit host grant")
                    require(dbpin(live)==before,"persistent revision denied grant changed store")
                    # Fail after event and revision INSERT, at the compare-and-swap head update.
                    live.db.execute("CREATE TRIGGER dev205_abort BEFORE UPDATE ON social_population_revision_heads_v1 "
                                    "BEGIN SELECT RAISE(ABORT,'dev205 rollback control'); END")
                    live.db.commit()
                    triggered=dbpin(live)
                    rollback=refusal(commit,"transaction/schema")
                    require(rollback and dbpin(live)==triggered and history(live.db,session)==old,
                            "persistent revision transactional rollback")
                    live.db.execute("DROP TRIGGER dev205_abort")
                    live.db.commit()
                    require(dbpin(live)==before,"persistent revision rollback exact original")
                    result=commit()
                    chain=history(live.db,session)
                    require(len(chain)==3 and chain[:2]==old and chain[-1][0]["credit_policy"]==PERSISTENT_POLICY
                            and chain[-1][0]==result["population"],"persistent revision exact append")
                    state=residency_snapshot(live.db,session,chain)
                    require(state==plan["source_boundary"]["residency"],"persistent revision old residency history")
                    eps=live.db.execute("SELECT episode,receipt FROM social_episodes_v1 WHERE session=? ORDER BY rowid",(session,)).fetchall()
                    for ep,raw in (eps[0],eps[-1]):
                        spec,_=historical(chain,json.loads(raw))
                        r,sha=_episode(live.db,session,ep,spec)
                        require((r,sha)==_episode(original.db,session,ep,spec),"persistent revision historical replay")
                    after=dbpin(live)
                    stale=refusal(commit,"stale or unsupported source") and dbpin(live)==after
                    old_checkpoint=refusal(lambda:_context(live,session,checkpoint,AUTH[key]),"exact two-revision chain")
                    live.close()
                    live=Cooperation(livepath)
                    cold=read_transition(live,original,audit,session,checkpoint,expected_event_sha256=result["sha256"],
                                         expected_grant_sha256=gpin,expected_plan_sha256=pin,**opts)
                    require(dbpin(live)==after,"persistent revision cold readback changed store")
                    corrupt=Cooperation(out/f"{key}-{arm}-tamper.sqlite")
                    try:
                        live.db.backup(corrupt.db)
                        corrupt.db.execute("UPDATE social_serial_persistent_expansion_v1 SET event='{}' WHERE session=?",(session,))
                        corrupt.db.commit()
                        tamper=refusal(lambda:history(corrupt.db,session),"persistent revision")
                    finally:
                        corrupt.close()
                    gates[key][arm]={"grant_refused":bad_grant,"rollback":rollback,"three_revisions":len(chain)==3,
                        "old_replay":True,"cold_readback":cold==result,"stale_refused":stale,"old_checkpoint_refused":old_checkpoint,
                        "tamper_refused":tamper,"original_and_audit_immutable":dbpin(original)==original_pin and dbpin(audit)==audit_pin,
                        "no_execution":not result["execution_authorized"] and result["native_allocations"]==0}
                    results[key][arm]={"event_sha256":result["sha256"],"grant_sha256":gpin,
                                      "plan_sha256":pin,"source_guard":result["event"]["source_guard"],
                                      "population_sha256":chain[-1][1],"historical_episodes":len(eps)}
                    _write(out/f"{key}-{arm}-event.json",result)
                finally:
                    live.close()
                    audit.close()
        finally:
            original.close()
    report={"contract":"serial-persistent-revision-probe-v1","status":"COMPLETED","sources":4,"arms":2,
            "results":results,"gates":gates,"revision_pass":all(all(all(g.values()) for g in arms.values()) for arms in gates.values()),
            "new_native_episodes":0,"execution_authorized":False}
    _write(out/"report.json",report)
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
