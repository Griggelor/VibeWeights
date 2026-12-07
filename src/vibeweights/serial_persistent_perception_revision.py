"""Actual append-only perceptual revision anchored in a completed learning store.

This is an encoder-only revision, not a population admission or executable
neural runtime. The original population revision and all historical receipts,
workspaces, learning steps and grants remain byte-identical.
"""
import hashlib,json
from pathlib import Path
from .qwen3_fragments import _hash,_hex
from .managed_serial_application import _idle
from .serial_persistent_revision import _raw,_quote,MAX_ROWS,MAX_BYTES,MAX_PROOF
from .serial_persistent_learning import LearningApplication
from .serial_persistent_ingress import plan_ingress
from .serial_persistent_runtime import _head_pin
from .serial_perception_migration import encode
from .social_serial import require

CONTRACT="serial-persistent-perception-revision-v1"
EVENT="serial_persistent_perception_revisions_v1"
HEAD="serial_persistent_perception_heads_v1"
SCHEMA={
EVENT:"CREATE TABLE "+EVENT+"(session TEXT PRIMARY KEY,revision INTEGER NOT NULL,record TEXT NOT NULL,sha TEXT NOT NULL)",
HEAD:"CREATE TABLE "+HEAD+"(session TEXT PRIMARY KEY,revision INTEGER NOT NULL,sha TEXT NOT NULL)"}


def full_guard(db,*,extended=False):
    """Cover every prior table/row AND schema object; only exact new tables excluded."""
    h=hashlib.sha256();count=size=0
    def add(value):
        nonlocal size
        raw=_raw(value).encode("utf-8");size+=len(raw)
        require(size<=MAX_BYTES,"perception revision baseline byte bound")
        h.update(len(raw).to_bytes(8,"big"));h.update(raw)
    objects=db.execute("SELECT type,name,tbl_name,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name").fetchall()
    for kind,name,table,sql in objects:
        if name in SCHEMA:
            require(extended and kind=="table" and table==name and sql==SCHEMA[name],
                    "perception revision exact extension schema")
            continue
        add([kind,name,table,sql])
        if kind!="table":continue
        rowid="WITHOUT ROWID" not in sql.upper()
        columns=[r[1] for r in db.execute("PRAGMA table_info("+_quote(name)+")")]
        query=("SELECT rowid,* FROM " if rowid else "SELECT * FROM ")+_quote(name)
        query+=" ORDER BY "+("rowid" if rowid else ",".join(_quote(c) for c in columns))
        for row in db.execute(query):
            count+=1;require(count<=MAX_ROWS,"perception revision baseline row bound")
            add([{"blob":v.hex()} if isinstance(v,bytes) else v for v in row])
    return {"sha256":h.hexdigest(),"rows":count,"bytes":size}


def _separate(live,app):
    hosts=(live,app.live,app.prior.live,app.original,app.audit)
    paths=[h.db.execute("PRAGMA database_list").fetchone()[2] for h in hosts]
    require(all(paths) and len({str(Path(p).resolve()) for p in paths})==len(paths)
            and len({id(h.db) for h in hosts})==len(paths),"perception revision independent stores")


def plan_revision(app,payloads,*,checkpoint_sha256,inputs_sha256,ingress_sha256,authority_sha256,seed):
    require(type(app) is LearningApplication,"perception revision exact learned source")
    _hex(authority_sha256);_hex(ingress_sha256)
    proposal=plan_ingress(app,payloads,expected_checkpoint_sha256=checkpoint_sha256,
                         expected_inputs_sha256=inputs_sha256,seed=seed)
    require(_hash(proposal)==ingress_sha256 and len(proposal["proposals"])==1,"perception revision exact ingress proposal")
    old=proposal["original_registry"];new=proposal["proposed_registry"]
    require(len(new)==len(old)+1 and all(new[k]==v for k,v in old.items()),"perception revision strictly additive registry")
    slot=proposal["proposals"][0]["slot"]
    require(all(w[slot]==0. for w,_,_,_ in app._current.values()),"perception revision neutral current weights")
    heads=_head_pin(app._current)
    require(heads==proposal["heads_sha256"]==app._boundary["current_heads_sha256"],"perception revision exact current heads")
    return {"contract":CONTRACT,"session":app.session,"revision":1,
            "population_sha256":app._learning["population_sha256"],
            "learning_sha256":app._learning_pin,"prior_checkpoint_sha256":checkpoint_sha256,
            "prior_boundary":app._boundary,"source_guard":full_guard(app.live.db),
            "inputs_sha256":inputs_sha256,"ingress_sha256":ingress_sha256,"seed":seed,
            "authority_sha256":authority_sha256,"old_registry":old,"registry":new,
            "impulse_sha256":proposal["proposed_impulse_sha256"],"current_heads_sha256":heads,
            "new_symbol":proposal["proposals"][0]["context"],"new_slot":slot,
            "native_execution_authorized":False,"learning_authorized":False,"admission_authorized":False}


def _replan(app,payloads,event):
    return plan_revision(app,payloads,checkpoint_sha256=event["prior_checkpoint_sha256"],
                         inputs_sha256=event["inputs_sha256"],ingress_sha256=event["ingress_sha256"],
                         authority_sha256=event["authority_sha256"],seed=event["seed"])


def commit_revision(live,app,payloads,event,*,expected_revision_sha256):
    _idle(live);_separate(live,app);_hex(expected_revision_sha256)
    actual=_replan(app,payloads,event)
    require(actual==event and _hash(actual)==expected_revision_sha256,"perception revision explicit event pin")
    db=live.db
    require(full_guard(db)==event["source_guard"],"perception revision exact baseline copy")
    db.execute("BEGIN IMMEDIATE")
    try:
        require(full_guard(db)==event["source_guard"],"perception revision stale baseline")
        for sql in SCHEMA.values():db.execute(sql)
        db.execute("INSERT INTO "+EVENT+" VALUES(?,?,?,?)",(app.session,1,_raw(event),expected_revision_sha256))
        db.execute("INSERT INTO "+HEAD+" VALUES(?,?,?)",(app.session,1,expected_revision_sha256))
        require(full_guard(db,extended=True)==event["source_guard"],"perception revision immutable baseline")
        db.commit()
    except BaseException:db.rollback();raise
    return expected_revision_sha256


class PerceptionRevision:
    """Cold, explicitly pinned encoder readback. No native run method."""
    def __init__(self,live,app,payloads,*,expected_revision_sha256):
        _idle(live);_separate(live,app);_hex(expected_revision_sha256)
        db=live.db
        rows=db.execute("SELECT session,revision,record,sha FROM "+EVENT+" WHERE length(record)<=? LIMIT 2",(MAX_PROOF,)).fetchall()
        require(len(rows)==1 and db.execute("SELECT COUNT(*) FROM "+EVENT).fetchone()[0]==1
                and rows[0][:2]==(app.session,1) and rows[0][3]==expected_revision_sha256,
                "perception revision exact event pin")
        event=json.loads(rows[0][2])
        require(_hash(event)==expected_revision_sha256 and _replan(app,payloads,event)==event,
                "perception revision exact prior source and proposal")
        self.live=live;self.app=app;self.event=event;self.pin=expected_revision_sha256
        self._check()

    def _check(self):
        db=self.live.db;e=self.event
        require(db.execute("SELECT session,revision,sha FROM "+HEAD).fetchall()==[(e["session"],1,self.pin)]
                and db.execute("SELECT session,revision,record,sha FROM "+EVENT).fetchall()==
                [(e["session"],1,_raw(e),self.pin)],"perception revision exact journal head")
        require(full_guard(db,extended=True)==e["source_guard"] and full_guard(self.app.live.db)==e["source_guard"],
                "perception revision exact immutable learned baseline")
        require(self.app.checkpoint()==e["prior_checkpoint_sha256"] and _head_pin(self.app._current)==e["current_heads_sha256"],
                "perception revision current source pin")

    def encode(self,payload):
        self._check()
        z=encode(self.event["registry"],payload)
        return z

    def replay(self,episode):
        self._check()
        return self.app.replay(episode)
