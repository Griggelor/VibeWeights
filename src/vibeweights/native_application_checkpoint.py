"""Append-only restart checkpoint for the bounded native numeric application.

The trusted host supplies already reconstructed immutable cores and an
independent verifier; no arbitrary import, path execution, or new admission.
A checkpoint binds an exact journal boundary, not just a reusable template.
"""
import json
import re
from .abi import ContractError
from .coalition import Cooperation
from .environment import identifier
from .native_application import NativeApplication
from .qwen3_fragments import _hash
from .social_learning import SocialPopulation
from .social_selection import _source
from .social_revisions import history

CONTRACT="native-application-checkpoint-v1"
LIMIT=256*1024

def _digest(value):
    if type(value) is not str or not re.fullmatch('[0-9a-f]{64}',value):
        raise ContractError("native checkpoint identity")
    return value

def _topology(plan):
    return {"devices":{d:r["required_bytes"] for d,r in plan["devices"].items()},
            "groups":sorted(({k:v for k,v in row.items() if k!="resident_bytes"} for row in plan["groups"]),
                            key=lambda row:tuple(row["owners"])),
            "unmanaged":plan["unmanaged"]}

def _tail(db,session,source):
    tail=source["episode_tail"]
    if tail is None:raise ContractError("native checkpoint missing receipt")
    row=db.execute("SELECT receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",
                   (session,tail[0])).fetchone()
    if row is None:raise ContractError("native checkpoint receipt missing")
    try:
        receipt=json.loads(row[0])
        if row[1]!=tail[1] or _hash(receipt)!=tail[1] or receipt["session"]!=session or receipt["episode"]!=tail[0]:
            raise ContractError("native checkpoint receipt integrity")
    except (ValueError,TypeError,KeyError) as exc:raise ContractError("native checkpoint receipt integrity") from exc

def save_native_checkpoint(app,*,verifier_sha256):
    """Persist exact boundary; repeated save at same boundary is idempotent."""
    if not isinstance(app,NativeApplication) or app.population.db.in_transaction:
        raise ContractError("native checkpoint requires idle application")
    _digest(verifier_sha256)
    db=app.population.db;plan=app._resource_plan();source=plan["source"]
    _tail(db,app.session,source)
    record={"contract":CONTRACT,"session":app.session,"oracle_id":app.oracle_id,
            "verifier_sha256":verifier_sha256,"population":app.population.spec,
            "source":source,"topology":_topology(plan),"weight_budgets":app._weights,
            "work_budget":app._work,"buffer_budget":app._buffers,"diagnostic_all_active":app._diagnostic}
    raw=json.dumps(record,sort_keys=True,separators=(',',':'),allow_nan=False)
    if len(raw.encode())>LIMIT:raise ContractError("native checkpoint size")
    sha=_hash(record)
    db.execute("BEGIN IMMEDIATE")
    try:
        if _source(app.population,app.session)!=source:raise ContractError("native checkpoint source changed")
        db.execute("""CREATE TABLE IF NOT EXISTS native_application_checkpoints_v1(
            session TEXT NOT NULL, sha TEXT NOT NULL, record TEXT NOT NULL, PRIMARY KEY(session,sha))""")
        db.execute("INSERT OR IGNORE INTO native_application_checkpoints_v1 VALUES(?,?,?)",(app.session,sha,raw))
        if db.execute("SELECT record FROM native_application_checkpoints_v1 WHERE session=? AND sha=?",(app.session,sha)).fetchone()!=(raw,):
            raise ContractError("native checkpoint collision or corruption")
        db.commit()
    except BaseException:
        db.rollback();raise
    return sha

def restore_native_checkpoint(cooperation,session,checkpoint_sha256,*,cores,oracle,oracle_id,verifier_sha256):
    """Reconstruct application against explicit trusted host bindings.

    The caller still owns exclusive runtime access and material acquisition.
    This does not auto-prepare resources, execute an episode, or migrate an
    old checkpoint onto a later population/history.
    """
    if not isinstance(cooperation,Cooperation) or cooperation.db.in_transaction or not callable(oracle):
        raise ContractError("native checkpoint restore contract")
    identifier(session);identifier(oracle_id);_digest(checkpoint_sha256);_digest(verifier_sha256)
    db=cooperation.db
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='native_application_checkpoints_v1'").fetchone() is None:
        raise ContractError("native checkpoint missing")
    row=db.execute("SELECT record FROM native_application_checkpoints_v1 WHERE session=? AND sha=? AND length(record)<=?",
                   (session,checkpoint_sha256,LIMIT)).fetchone()
    if row is None:raise ContractError("native checkpoint missing or oversized")
    try:
        m=json.loads(row[0])
        if (set(m)!={"contract","session","oracle_id","verifier_sha256","population","source","topology",
                    "weight_budgets","work_budget","buffer_budget","diagnostic_all_active"}
            or _hash(m)!=checkpoint_sha256 or m["contract"]!=CONTRACT or m["session"]!=session
            or m["oracle_id"]!=oracle_id or m["verifier_sha256"]!=verifier_sha256):
            raise ContractError("native checkpoint identity or verifier mismatch")
    except (ValueError,TypeError,KeyError) as exc:raise ContractError("native checkpoint identity or verifier mismatch") from exc
    chain=history(db,session);spec=m["population"]
    if not chain or chain[-1][0]!=spec or chain[-1][1]!=m["source"]["population_sha256"]:
        raise ContractError("native checkpoint stale population")
    cores=tuple(cores)
    if len(cores)!=len(spec["cores"]) or {c.id:c.artifact_sha256 for c in cores}!=spec["cores"]:
        raise ContractError("native checkpoint core binding")
    pop=SocialPopulation(cooperation,cores,width=spec["width"],credit_policy=spec.get("credit_policy","leave-one-out-v1"),
        impulse_source_sha256=spec.get("impulse_source_sha256"),head_policy=spec.get("head_policy","online-sgd-v1"),
        reference_abi=spec.get("reference_abi"),self_credit_policy=spec.get("self_credit_policy","magnitude-v1"),
        experimental_policy=spec.get("experimental_policy"))
    if pop.spec!=spec or _source(pop,session)!=m["source"]:
        raise ContractError("native checkpoint stale journal boundary")
    _tail(db,session,m["source"])
    app=NativeApplication(pop,session,oracle=oracle,oracle_id=oracle_id,weight_budgets=m["weight_budgets"],
                         work_budget=m["work_budget"],buffer_budget=m["buffer_budget"],
                         diagnostic_all_active=m["diagnostic_all_active"])
    if _topology(app._resource_plan())!=m["topology"]:
        raise ContractError("native checkpoint resource topology mismatch")
    return app
