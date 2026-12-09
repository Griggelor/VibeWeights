"""Plan or explicitly commit the official seventh-owner admission on a copy.

Requires a completed full-application dev236 binding, external proof and
authority pins, the exact dev236 proposal, and a fresh full historical view.
Without --seven-admission-event-pin this is read-only planning.
"""
import json,shutil,sqlite3,zipfile
from pathlib import Path
from vibeweights.coalition import Cooperation
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_persistent_runtime import _head_pin
from vibeweights.serial_seven_admission import (TABLE,PREVIOUS,CURRENT,HEADS,STAGING_GUARD,guard,
                                               plan_admission,commit_admission,SevenAdmission)
from vibeweights.abi import ContractError
from probe_graph_serial_seven_full_binding import STAGING_ZIP,STAGING_REPORT,PROPOSAL
from probe_graph_serial_frozen_shortest_baseline import diagnose
from probe_graph_serial_shortest_ingress import restore_readback
from probe_graph_serial_six_continuation import main
from probe_graph_serial_selection_readback import require

def refuse(call):
    try:call()
    except (ContractError,sqlite3.Error):return True
    raise ContractError("seven admission expected refusal")

def admit(a,prior,view,peers,data,baseline):
    require(a.seven_binding is not None and a.seven_binding_pin is not None
            and a.seven_authority_pin is not None and a.dev236_staging_zip is not None,
            "seven admission explicit binding and authority inputs")
    require(digest(a.dev236_staging_zip)==STAGING_ZIP,"seven admission exact proposal archive")
    with zipfile.ZipFile(a.dev236_staging_zip) as z:
        proposal=json.loads(z.read("actual/proposal.json"));staging=json.loads(z.read("actual/report.json"))
    require(_hash(proposal)==PROPOSAL and _hash(staging)==STAGING_REPORT
            and staging["measurement_pass"] and all(staging["gates"].values()),
            "seven admission original staged measurement")
    proof=json.loads((a.seven_binding/"report.json").read_text())
    traces=json.loads((a.seven_binding/"traces.json").read_text())
    event=plan_admission(view,proposal,proof,traces,expected_proof_sha256=a.seven_binding_pin,
                         authority_sha256=a.seven_authority_pin);pin=_hash(event)
    report={"contract":"dev237-official-seven-admission-probe-v1","status":"PLANNED_ONLY",
            "event_sha256":pin,"binding_sha256":a.seven_binding_pin,"proposal_sha256":PROPOSAL,
            "admission_pass":False,"official_population_revision":3,"projected_revision":4,
            "native_execution_authorized":False,"learning_authorized":False,"actual_population_episodes":0}
    if a.seven_admission_event_pin is None:return report,{"event":event}
    require(a.seven_admission_event_pin==pin,"seven admission explicit exact event pin")
    src=a.actual_revision/"live.sqlite";before=digest(src);target=a.output/"admitted.sqlite"
    require(not target.exists(),"seven admission target absent")
    shutil.copyfile(src,target);require(digest(target)==before,"seven admission exact source copy")
    host=Cooperation(target);s=event["session"]
    try:
        # Fault injection at CAS after both inserts, within official commit.
        host.db.set_authorizer(lambda action,t,*args:sqlite3.SQLITE_DENY
               if action==sqlite3.SQLITE_UPDATE and t=="social_population_revision_heads_v1" else sqlite3.SQLITE_OK)
        try:
            rollback=refuse(lambda:commit_admission(host,view,proposal,proof,traces,event,expected_event_sha256=pin))
        finally:host.db.set_authorizer(None)
        require(guard(host.db)==STAGING_GUARD and not host.db.in_transaction,"seven admission exact failed CAS rollback")
        wrong=refuse(lambda:commit_admission(host,view,proposal,proof,traces,event,expected_event_sha256="0"*64))
        commit_admission(host,view,proposal,proof,traces,event,expected_event_sha256=pin)
        duplicate=refuse(lambda:commit_admission(host,view,proposal,proof,traces,event,expected_event_sha256=pin))
    finally:host.close()
    host=Cooperation(target)
    try:
        host.db.execute("PRAGMA query_only=ON")
        cold=SevenAdmission(host,view,proposal,proof,traces,expected_event_sha256=pin)
        ids=[r[0] for r in host.db.execute("SELECT episode FROM social_episodes_v1 WHERE session=? ORDER BY rowid",(s,))]
        require(len(ids)==1346,"seven admission same session exact receipt count")
        samples=[ids[0],ids[-1]]
        replay=[cold.replay(i)["receipt_sha256"] for i in samples]
        gates={"actual_full_binding":True,"exact_old_guard":guard(host.db,event=event)==STAGING_GUARD,
               "actual_rollback":rollback,"wrong_pin_refused":wrong,"duplicate_refused":duplicate,
               "exact_cold_heads":_head_pin(cold.bases)==HEADS and cold.checkpoint()==pin,
               "old_history_preserved":len(ids)==1346 and len(replay)==2,
               "official_revision4":host.db.execute("SELECT revision,spec_sha FROM social_population_revision_heads_v1 WHERE session=?",(s,)).fetchone()==(4,CURRENT),
               "original_source_unchanged":digest(src)==before}
        require(all(gates.values()),"seven admission actual gates")
    finally:host.close()
    report.update(status="COMPLETED",admission_pass=True,official_population_revision=4,gates=gates,
                  admitted_database_sha256=digest(target),prior_session_episodes=1346,heads_sha256=HEADS,
                  actual_imported_steps=54,old_receipt_sample_sha256=replay)
    return report,{"event":event}

if __name__=="__main__":
    main(readback=lambda a,p,d:restore_readback(a,p,d,
         after=lambda a,p,c,t,r:diagnose(a,p,c,t,r,after=admit)))
