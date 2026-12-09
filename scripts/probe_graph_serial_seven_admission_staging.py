"""Actual dev235 import rehearsal, separate from the official population head.

This journal is a cold proposal only. No official revision is appended,
no native execution, no learning authority. The full historical application
qualification is mandatory before a future actual admission.
"""
import argparse,hashlib,json,math,shutil,sqlite3,tempfile,zipfile
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash,_hex,_write
from vibeweights.social_serial import require
from vibeweights.serial_temporal_peer import NEW_OWNER,expanded_heads
from vibeweights.serial_persistent_runtime import _head_pin
from probe_graph_serial_seventh_snapshot_preflight import snapshot
from probe_graph_serial_seven_material_snapshot import PINS,PROJECTED,COHORT,load_json
from probe_graph_serial_seven_assimilation_cohort import audit
from replay_dev235_material_experiment import audit_arm,REPORT,RECORDS

CONTRACT="serial-seven-admission-staging-v1"
TABLE="serial_seven_admission_proposal_v1"
SCHEMA="CREATE TABLE "+TABLE+"(session TEXT PRIMARY KEY,record TEXT NOT NULL,sha TEXT NOT NULL)"
ARCHIVE="0fbb38d42e9aa77312065c43363187d0879e4ddc184cca7b67585e2ee7c7eb88"
REPLAY="d5aaac7c59c2ae605359fc62fcc11eb9811ff5127e3d82ed32d5df4ca18e536e"
FINAL="d2c7aa4afed0148753f521d94538c81753954b6a224338bdf2f02831ec545257"
SOURCE="77518e980748096de883cdc66323979c4200023baf97b9663e1c0dcb5273eb82"
GATES={"actual_activation_learning","frozen_heads_exact","frozen_no_new_competence","new_causal_independent",
       "new_natural_exact","new_no_old_interference","old_retention","opaque_zero_native"}

def raw(v):
    return json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False)

def guard(db,*,extended=False):
    """All schema and all rows; only the exact proposal table may be omitted."""
    h=hashlib.sha256();count=size=0;seen=False
    def add(v):
        nonlocal size
        b=raw(v).encode();size+=len(b);require(size<=128*1024*1024,"seven staging guard byte cap")
        h.update(len(b).to_bytes(8,"big"));h.update(b)
    def quote(v):return '"'+v.replace('"','""')+'"'
    for kind,name,table,sql in db.execute("SELECT type,name,tbl_name,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name"):
        if name==TABLE:
            require(extended and kind=="table" and table==name and sql==SCHEMA,"seven staging exact proposal schema")
            seen=True;continue
        add([kind,name,table,sql])
        if kind!="table":continue
        cols=[r[1] for r in db.execute("PRAGMA table_info("+quote(name)+")")]
        rowid="WITHOUT ROWID" not in sql.upper()
        q=("SELECT rowid,* FROM " if rowid else "SELECT * FROM ")+quote(name)
        q+=" ORDER BY "+("rowid" if rowid else ",".join(quote(c) for c in cols))
        for row in db.execute(q):
            count+=1;require(count<=100000,"seven staging guard row cap")
            add([{"blob":v.hex()} if isinstance(v,bytes) else v for v in row])
    require(seen==extended,"seven staging proposal presence")
    return {"sha256":h.hexdigest(),"rows":count,"bytes":size}

def bases_for(rows,owners):
    out={}
    for o,p,w,n,h,a in rows:
        require((o,p) not in out and o in owners and p in (set(owners)-{o})|{""}
                and type(w) is list and len(w)==32 and all(type(v) in (float,int) and math.isfinite(v) for v in w)
                and type(n) is int and n>=0 and type(a) is str and (n>0 or h==""),
                "seven staging exact head record")
        if n:_hex(h)
        out[o,p]=(tuple(w),n,h,a)
    require(set(out)=={(o,p) for o in owners for p in ["",*sorted(set(owners)-{o})]},
            "seven staging exact head topology")
    return out

def plan(db,revision,report,records,replay,data,excluded):
    require(_hash(report)==REPORT and _hash(records)==RECORDS==report["evidence_sha256"]
            and _hash(replay)==REPLAY and replay["replay_pass"] is True
            and replay["source_report_sha256"]==REPORT and replay["source_records_sha256"]==RECORDS
            and report["source_database_sha256"]==SOURCE and report["source_unchanged"] and report["cold_released"]
            and report["full_application_readback"] is False and report["admission_authorized"] is False,
            "seven staging exact measured material experiment only")
    event,g,old,steps,count=snapshot(db,revision)
    require(_hash(data)==COHORT,"seven staging exact cohort")
    audit(data,excluded)
    initial=expanded_heads(old,g["owners"]);owners=report["owners"];grant=records["grant"]
    require(_head_pin(initial)==PROJECTED==grant["initial_heads_sha256"]
            and grant["owners"]==owners and grant["revision_sha256"]==_hash(event)
            and grant["prior_checkpoint_sha256"]==event["prior_checkpoint_sha256"]
            and grant["encoder_sha256"]==event["impulse_sha256"] and _hash(grant)==report["experiment"]["grant_sha256"],
            "seven staging source/experiment binding")
    experiment=report["experiment"]
    require(experiment["measurement_pass"] is True and experiment["assimilation_pass"] is True
            and set(experiment["scientific"])==GATES and all(v is True for v in experiment["scientific"].values())
            and experiment["actual_experiment_episodes"]==512 and experiment["actual_population_episodes"]==0
            and experiment["admission_authorized"] is False and experiment["persistent_runtime_changed"] is False,
            "seven staging actual positive experiment")
    actual={k:audit_arm(v,data,event["registry"],initial,grant,experiment["arms"][k])
            for k,v in records["arms"].items()}
    require(actual==replay["arms"] and replay["recomputed_steps"]==54 and replay["episodes"]==512
            and replay["workspaces"]==2054 and replay["consumed_transfers"]==404,
            "seven staging independently replay exact evidence")
    p=records["arms"]["plastic"];f=records["arms"]["frozen"]
    final=bases_for(p["final_heads"],owners);frozen=bases_for(f["final_heads"],owners)
    require(frozen==initial and _head_pin(final)==FINAL==p["final_heads_sha256"]
            and all(final[k]==v for k,v in initial.items() if k!=(NEW_OWNER,""))
            and final[NEW_OWNER,""][1]==54 and final[NEW_OWNER,""][2]==p["steps"][-1]["sha256"]
            and final[NEW_OWNER,""][0][17]>.35
            and all(x==0. for i,x in enumerate(final[NEW_OWNER,""][0]) if i!=17),
            "seven staging preserve 48 heads and exact actual learned newcomer")
    session=event["session"];prior=event["population_sha256"]
    require(db.execute("SELECT revision,spec_sha FROM social_population_revision_heads_v1 WHERE session=?",(session,)).fetchone()==(3,prior),
            "seven staging original official population head")
    text,pin=db.execute("SELECT spec,spec_sha FROM social_population_revisions_v1 WHERE session=? AND revision=3",(session,)).fetchone()
    spec=json.loads(text)
    require(_hash(spec)==pin==prior and spec["cores"]==g["owners"]
            and spec["credit_policy"]=="serial-context-six-persistent-v1"
            and report["total_owned_bytes"]==991072<=1048576,
            "seven staging exact previous spec and owned bytes")
    projected={**spec,"cores":owners,"credit_policy":"serial-context-seven-persistent-v1",
               "impulse_source_sha256":event["impulse_sha256"]}
    return {"contract":CONTRACT,"status":"STAGED_NOT_ADMITTED","session":session,"projected_revision":4,
            "previous_population_sha256":prior,"projected_population_sha256":_hash(projected),"projected_spec":projected,
            "source_guard":guard(db),"source_database_sha256":SOURCE,"source_revision_sha256":_hash(event),
            "source_checkpoint_sha256":event["prior_checkpoint_sha256"],"old_heads_sha256":_head_pin(old),
            "initial_heads_sha256":PROJECTED,"heads":p["final_heads"],"heads_sha256":FINAL,
            "actual_imported_head_step_sha256":p["steps"][-1]["sha256"],"actual_imported_steps":54,
            "actual_experiment_sha256":REPORT,"actual_records_sha256":RECORDS,"actual_replay_sha256":REPLAY,
            "actual_experiment_grant_sha256":_hash(grant),"actual_experiment_final_sha256":p["final_experiment_sha256"],
            "prior_session_episodes":count,"prior_sgd_steps":steps,"total_owned_bytes":report["total_owned_bytes"],
            "full_application_readback_required":True,"official_population_changed":False,
            "native_execution_authorized":False,"learning_authorized":False,"admission_authorized":False}

def stage(db,event,*,expected_sha256):
    require(_hash(event)==expected_sha256 and event["contract"]==CONTRACT
            and event["status"]=="STAGED_NOT_ADMITTED" and event["full_application_readback_required"] is True
            and all(event[k] is False for k in ("official_population_changed","native_execution_authorized","learning_authorized","admission_authorized"))
            and not db.in_transaction,"seven staging explicit cold proposal pin")
    db.execute("BEGIN IMMEDIATE")
    try:
        require(guard(db)==event["source_guard"],"seven staging stale or changed source")
        db.execute(SCHEMA)
        db.execute("INSERT INTO "+TABLE+" VALUES(?,?,?)",(event["session"],raw(event),expected_sha256))
        require(guard(db,extended=True)==event["source_guard"],"seven staging immutable original rows")
        db.commit()
    except BaseException:db.rollback();raise
    return expected_sha256

def restore(db,event,*,expected_sha256):
    require(_hash(event)==expected_sha256 and db.execute("SELECT session,record,sha FROM "+TABLE).fetchall()==
            [(event["session"],raw(event),expected_sha256)],"seven staging exact cold proposal")
    require(guard(db,extended=True)==event["source_guard"] and db.execute(
        "SELECT revision,spec_sha FROM social_population_revision_heads_v1 WHERE session=?",(event["session"],)).fetchone()
        ==(3,event["previous_population_sha256"]),"seven staging unchanged official population")
    return bases_for(event["heads"],event["projected_spec"]["cores"])

def refuse(call):
    try:call()
    except (ContractError,sqlite3.Error):return True
    raise ContractError("seven staging expected refusal")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",type=Path,required=True);parser.add_argument("--output",type=Path,required=True)
    a=parser.parse_args();torch.set_num_threads(2)
    require(digest(a.archive)==ARCHIVE,"seven staging exact original evidence archive")
    a.output.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="dev236-stage-") as temp:
        root=Path(temp)
        with zipfile.ZipFile(a.archive) as z:
            report=json.loads(z.read("actual/report.json"));records=json.loads(z.read("actual/records.json"))
            replay=json.loads(z.read("replay/report.json"))
            for k in ("dev223-actual-revision.zip","VibeWeights_dev233_ASSIMILATION_COHORT.zip"):
                (root/k).write_bytes(z.read("inputs/"+k))
        revision=root/"dev223-actual-revision.zip";cohort=root/"VibeWeights_dev233_ASSIMILATION_COHORT.zip"
        require(digest(revision)==PINS["revision"] and digest(cohort)==PINS["cohort"],"seven staging exact source and cohort ZIPs")
        source=root/"original.sqlite"
        with zipfile.ZipFile(revision) as z:source.write_bytes(z.read("live.sqlite"))
        require(digest(source)==SOURCE,"seven staging exact original database")
        db=sqlite3.connect(source.as_uri()+"?mode=ro",uri=True)
        try:
            event=plan(db,load_json(revision,"report.json"),report,records,replay,
                       {p:load_json(cohort,"cohort/"+p+".json") for p in ("practice","held")},
                       load_json(cohort,"cohort/excluded.json"))
        finally:db.close()
        pin=_hash(event);target=a.output/"staged.sqlite";shutil.copyfile(source,target)
        db=sqlite3.connect(target)
        try:
            # SQLite authorizer injects failure after the new table has been
            # created, before its row is inserted. DDL must roll back too.
            db.set_authorizer(lambda action,t,*args:sqlite3.SQLITE_DENY if action==sqlite3.SQLITE_INSERT and t==TABLE else sqlite3.SQLITE_OK)
            rollback=refuse(lambda:stage(db,event,expected_sha256=pin))
            db.set_authorizer(None)
            require(guard(db)==event["source_guard"] and not db.in_transaction,"seven staging rollback exact")
            wrong=refuse(lambda:stage(db,event,expected_sha256="0"*64))
            stage(db,event,expected_sha256=pin)
            duplicate=refuse(lambda:stage(db,event,expected_sha256=pin))
        finally:db.close()
        db=sqlite3.connect(target.as_uri()+"?mode=ro",uri=True)
        try:
            heads=restore(db,event,expected_sha256=pin)
            cold=_head_pin(heads)==FINAL;wrong_cold=refuse(lambda:restore(db,event,expected_sha256="0"*64))
        finally:db.close()
        corrupt=root/"corrupt.sqlite";shutil.copyfile(target,corrupt)
        db=sqlite3.connect(corrupt)
        try:
            db.execute("UPDATE "+TABLE+" SET sha=?",("0"*64,));db.commit()
            tamper=refuse(lambda:restore(db,event,expected_sha256=pin))
        finally:db.close()
        stale=root/"stale.sqlite";shutil.copyfile(source,stale)
        db=sqlite3.connect(stale)
        try:
            db.execute("UPDATE social_population_revision_heads_v1 SET spec_sha=? WHERE session=?",("0"*64,event["session"]));db.commit()
            stale_refused=refuse(lambda:stage(db,event,expected_sha256=pin))
            require(not db.in_transaction,"seven staging stale rollback")
        finally:db.close()
        gates={"actual_experiment_replayed":True,"all_original_rows_exact":True,"rollback_exact":rollback,
               "wrong_pin_refused":wrong,"duplicate_refused":duplicate,"cold_restore":cold,
               "wrong_cold_pin_refused":wrong_cold,"tampered_proposal_refused":tamper,"stale_source_refused":stale_refused,
               "original_database_unchanged":digest(source)==SOURCE,"official_population_unchanged":True}
        require(all(gates.values()),"seven staging actual transaction gates")
    _write(a.output/"proposal.json",event)
    result={"contract":"dev236-actual-seven-admission-staging-v1","status":"COMPLETED","measurement_pass":True,
            "gates":gates,"proposal_sha256":pin,"source_guard":event["source_guard"],"heads_sha256":FINAL,
            "actual_imported_steps":54,"prior_session_episodes":event["prior_session_episodes"],
            "original_heads":36,"new_heads":13,"projected_heads":49,"staged_database_sha256":digest(target),
            "official_population_revision":3,"projected_revision":4,"full_application_readback":False,
            "actual_population_episodes":0,"admission_authorized":False}
    _write(a.output/"report.json",result);print(json.dumps(result,indent=2))

if __name__=="__main__":main()
