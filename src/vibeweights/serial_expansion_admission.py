"""Explicit proof-bound managed serial population revision.

The trusted host has exclusive idle ownership of the prepared parent,
candidate and separate qualification audit. The operation changes only
the append-only population revision and its proof-bound event. It does
not train, allocate, select, archive, or authorize a generic migration.
The returned SocialPopulation is a research handle; expanded managed
checkpoint/restore and bounded application API are a separate step.
"""
import json

from .abi import ContractError
from .qwen3_fragments import _hash
from .social_learning import SocialPopulation
from .social_serial import FOUR_POLICY,normalize_budget
from .social_revisions import (history,create_revision_table,serial_expansion_shape,
    SERIAL_EXPANSION,_decode)
from .managed_serial_application import _boundary,_idle,_weight_cap,MAX_RECORD,IMPULSE
from .serial_expansion_qualification import read_serial_expansion


def require(ok,why):
    if not ok:raise ContractError(why)


def _raw(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)


def admit_serial_expansion(app,audit,candidate,proof_sha256,*,weight_budget_bytes,serial_budget):
    """Revalidate actual independent proof and commit exactly one revision.

    Cap is for the already prepared combined owned persistent payload;
    use serial_expansion_staging for cap-before-constructor. Exclusive
    owner of parent+candidate is transferred to caller upon success.
    Old app cannot run or release a changed population via its old API.
    Caller must explicitly release the returned population's material.
    """
    _idle(app.cooperation)
    proof=read_serial_expansion(app,audit,candidate,proof_sha256)
    require(sum(r["bytes"] for r in proof["materials"])<=_weight_cap(weight_budget_bytes),
        "serial admission production weight cap")
    budget=normalize_budget(serial_budget)
    previous=app._spec;current=proof["prospective_spec"]
    require(serial_expansion_shape(previous,current),"serial admission exact additive topology")
    require(budget==proof["serial_budget"],"serial admission qualification budget mismatch")
    grown=SocialPopulation(app.cooperation,[*app._pop.cores.values(),candidate],width=32,
        credit_policy=FOUR_POLICY,impulse_source_sha256=IMPULSE)
    require(grown.spec==current,"serial admission exact prospective spec")
    db=app.cooperation.db;session=app.session;source=proof["parent_source"]
    event={"contract":SERIAL_EXPANSION,"session":session,"previous":_hash(previous),
        "current":_hash(current),"owner":candidate.id,"proof":proof_sha256,"parent_source":source,
        "weight_budget_bytes":weight_budget_bytes,"serial_budget":budget}
    raw=_raw(proof);require(len(raw.encode())<=MAX_RECORD and _hash(proof)==proof_sha256,"serial admission proof pin")
    db.execute("BEGIN IMMEDIATE")
    try:
        require(history(db,session)==[(previous,_hash(previous))] and _boundary(db,session,previous)==source,
            "serial admission stale parent")
        require(not db.execute("SELECT 1 FROM social_heads_v1 WHERE session=? AND (owner=? OR peer=?) LIMIT 1",
            (session,candidate.id,candidate.id)).fetchone(),"serial admission candidate has history")
        _decode(_raw(current),_hash(current))
        create_revision_table(db)
        db.execute("""CREATE TABLE IF NOT EXISTS social_serial_expansion_v1(
            session TEXT PRIMARY KEY,event TEXT NOT NULL,sha TEXT NOT NULL)""")
        db.execute("INSERT OR IGNORE INTO managed_serial_records_v1 VALUES(?,?,?)",(session,proof_sha256,raw))
        require(db.execute("SELECT record FROM managed_serial_records_v1 WHERE session=? AND sha=?",
            (session,proof_sha256)).fetchone()==(raw,),"serial admission immutable proof conflict")
        db.execute("INSERT INTO social_serial_expansion_v1 VALUES(?,?,?)",(session,_raw(event),_hash(event)))
        db.execute("INSERT INTO social_population_revisions_v1 VALUES(?,?,?,?,?)",
            (session,1,_hash(previous),_raw(current),_hash(current)))
        db.execute("INSERT INTO social_population_revision_heads_v1 VALUES(?,?,?)",(session,1,_hash(current)))
        require(history(db,session)==[(previous,_hash(previous)),(current,_hash(current))],
            "serial admission revision integrity")
        db.commit()
    except BaseException:
        db.rollback();raise
    return {"population":grown,"event":event,"sha256":_hash(event)}
