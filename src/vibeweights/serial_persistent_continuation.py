"""One explicit frozen continuation of an exhausted measured persistent grant.

The existing session, revision, original prefix and all preceding receipts
remain unchanged. Episode/workspace and checkpoint-head writes co-commit.
A trusted exclusive host supplies externally pinned transition/checkpoints.
No learning, generic grant renewal or native construction during recovery.
"""
import json
import sqlite3

from .abi import ContractError
from .qwen3_fragments import _hash, _hex
from .environment import identifier
from .managed_serial_application import _idle, _episode
from .serial_persistent_revision import _source_guard, _raw, _event_row, MAX_PROOF
from .serial_persistent_runtime import (PersistentSerialApplication, PersistentPopulation,
    execution_grant, _receipt, _head_pin, _prefix_limits, _MARKER, APPEND, TABLE as OLD_TABLE,
    CHECKPOINT as OLD_CHECKPOINT, PERSISTENT_POLICY)
from .social_revisions import history, historical
from .social_selection import residency_snapshot
from .serial_perception_migration import encode
from .social_serial import require

CONTRACT="serial-persistent-frozen-continuation-v1"
CHECKPOINT="serial-persistent-continuation-checkpoint-v1"
EVENT="serial_persistent_continuation_events_v1"
JOURNAL="serial_persistent_continuation_checkpoints_v1"
HEAD="serial_persistent_continuation_heads_v1"
TABLES=(EVENT,JOURNAL,HEAD)
MAX_CONTINUATION=16
MAX_TOTAL=128
_MARK=object()


def _old_checkpoints(db,session):
    rows=db.execute("SELECT rowid,session,sha,record FROM "+OLD_TABLE+" ORDER BY rowid LIMIT 129").fetchall()
    require(1<=len(rows)<=128 and all(s==session and _hash(json.loads(raw))==sha for _,s,sha,raw in rows),
            "continuation prior checkpoint journal")
    return _hash(rows)


def _grant(transition,g):
    require(g==execution_grant(transition,authority_sha256=g["authority_sha256"],
            verifier_sha256=g["verifier_sha256"],oracle_id=g["oracle_id"],max_new_episodes=g["max_new_episodes"]),
            "continuation exact frozen grant")


def _old_cp(db,session,pin):
    _hex(pin)
    row=db.execute("SELECT record FROM "+OLD_TABLE+" WHERE session=? AND sha=? AND length(record)<=?",
                   (session,pin,MAX_PROOF)).fetchone()
    require(row is not None,"continuation prior checkpoint missing")
    cp=json.loads(row[0])
    require(_hash(cp)==pin and cp["contract"]==OLD_CHECKPOINT and cp["session"]==session,
            "continuation prior checkpoint integrity")
    return cp


def plan_rollover(app,prior_checkpoint,new_grant):
    _idle(app.live)
    require(type(app) is PersistentSerialApplication and app.resources()["resident_bytes"]==0,
            "continuation exact cold prior application")
    boundary=app._read_boundary();cp=_old_cp(app.live.db,app.session,prior_checkpoint)
    require(boundary==app._boundary==cp["boundary"] and cp["execution_grant_sha256"]==app._grant_pin
            and cp["weight_budget_bytes"]==app._cap and cp["event_sha256"]==app._event_pin
            and cp["plan_sha256"]==app._event["plan_sha256"]
            and boundary["new_episodes"]==app._grant["max_new_episodes"],
            "continuation exhausted externally pinned checkpoint")
    transition={"event":app._event,"sha256":app._event_pin}
    _grant(transition,new_grant)
    require(new_grant["oracle_id"]!=app._grant["oracle_id"] and
            1<=new_grant["max_new_episodes"]<=MAX_CONTINUATION and
            boundary["new_episodes"]+new_grant["max_new_episodes"]<=MAX_TOTAL,
            "continuation distinct bounded grant")
    return {"contract":CONTRACT,"session":app.session,"transition_sha256":app._event_pin,
            "population_sha256":app._chain[-1][1],"prior_checkpoint_sha256":prior_checkpoint,
            "prior_checkpoint_journal_sha256":_old_checkpoints(app.live.db,app.session),
            "prior_boundary":boundary,"prior_grant":app._grant,"prior_grant_sha256":app._grant_pin,
            "grant":new_grant,"grant_sha256":_hash(new_grant),"weight_budget_bytes":app._cap,
            "learning_authorized":False}


def _checkpoint(event,pin,sequence,previous,boundary,episode=None,receipt=None,payload=None):
    return {"contract":CHECKPOINT,"session":event["session"],"continuation_sha256":pin,
            "sequence":sequence,"previous_sha256":previous,"boundary":boundary,
            "episode":episode,"receipt_sha256":receipt,"payload_sha256":payload}


def commit_rollover(app,prior_checkpoint,new_grant,*,expected_continuation_sha256):
    event=plan_rollover(app,prior_checkpoint,new_grant);pin=_hash(event)
    require(pin==expected_continuation_sha256,"continuation explicit event pin")
    db=app.live.db;session=app.session
    cp=_checkpoint(event,pin,0,prior_checkpoint,event["prior_boundary"])
    cp_pin=_hash(cp)
    db.execute("BEGIN IMMEDIATE")
    try:
        require(app._read_boundary()==event["prior_boundary"] and
                _old_checkpoints(db,session)==event["prior_checkpoint_journal_sha256"],
                "continuation stale source")
        db.execute("CREATE TABLE "+EVENT+"(session TEXT PRIMARY KEY,event TEXT NOT NULL,sha TEXT NOT NULL)")
        db.execute("CREATE TABLE "+JOURNAL+"(session TEXT NOT NULL,sequence INTEGER NOT NULL,previous TEXT NOT NULL,"
                   "record TEXT NOT NULL,sha TEXT NOT NULL,PRIMARY KEY(session,sequence))")
        db.execute("CREATE TABLE "+HEAD+"(session TEXT PRIMARY KEY,sequence INTEGER NOT NULL,sha TEXT NOT NULL)")
        db.execute("INSERT INTO "+EVENT+" VALUES(?,?,?)",(session,_raw(event),pin))
        db.execute("INSERT INTO "+JOURNAL+" VALUES(?,?,?,?,?)",(session,0,prior_checkpoint,_raw(cp),cp_pin))
        db.execute("INSERT INTO "+HEAD+" VALUES(?,?,?)",(session,0,cp_pin))
        db.commit()
    except BaseException:
        db.rollback();raise
    return {"event":event,"sha256":pin,"checkpoint_sha256":cp_pin}


def _read_event(db,session,pin):
    _hex(pin)
    row=db.execute("SELECT event,sha FROM "+EVENT+" WHERE session=? AND length(event)<=?",(session,MAX_PROOF)).fetchone()
    require(row is not None and row[1]==pin and db.execute("SELECT COUNT(*) FROM "+EVENT).fetchone()[0]==1,
            "continuation externally pinned event")
    event=json.loads(row[0])
    require(_hash(event)==pin and event["contract"]==CONTRACT and event["session"]==session
            and event["learning_authorized"] is False,"continuation event integrity")
    return event


def _scan(app):
    """Cold scan of the original prefix, prior frozen grant, and new suffix.

    Produce independently reconstructed boundary for every continuation
    checkpoint; validate actual receipts/workspaces, no native allocation.
    """
    db=app.live.db;original=app.original.db;session=app.session;e=app._continuation
    require(history(db,session)==app._chain and _event_row(db,session)[0]==app._event
            and _read_event(db,session,app._continuation_pin)==e
            and residency_snapshot(db,session,app._chain)==app._plan["source_boundary"]["residency"],
            "continuation exact revision/residency")
    require(db.execute("SELECT COUNT(*) FROM social_serial_persistent_expansion_v1").fetchone()[0]==1,
            "continuation exclusive transition")
    limits=_prefix_limits(original)
    require(_source_guard(original,session)==app._event["source_guard"]==
            _source_guard(db,session,prefix_limits=limits,continuation_tables=TABLES),
            "continuation immutable original history")
    require(_old_checkpoints(db,session)==e["prior_checkpoint_journal_sha256"],
            "continuation immutable prior checkpoint journal")
    prior=e["prior_boundary"]["new_episodes"]
    rows=db.execute("SELECT rowid,session,episode FROM social_episodes_v1 WHERE rowid>? ORDER BY rowid LIMIT ?",
                    (limits[APPEND[0]],MAX_TOTAL+1)).fetchall()
    require(prior<=len(rows)<=prior+app._grant["max_new_episodes"]<=MAX_TOTAL,
            "continuation bounded episode suffix")
    work=db.execute("SELECT rowid,scope,sha FROM serial_workspace_receipts_v1 WHERE rowid>? ORDER BY rowid LIMIT ?",
                    (limits[APPEND[1]],MAX_TOTAL*32+1)).fetchall()
    require(len(work)<=MAX_TOTAL*32,"continuation workspace bound")
    episodes=[];seen=set();cursor=0;boundaries=[];suffix=[]
    def boundary():
        return {"population_sha256":app._chain[-1][1],"event_sha256":app._event_pin,
                "original_guard":app._event["source_guard"],"head_bases_sha256":_head_pin(app._bases),
                "historical_episodes":app._plan["source_boundary"]["episodes"],"new_episodes":len(episodes),
                "episode_suffix_sha256":_hash(episodes),"workspace_suffix_sha256":_hash(work[:cursor]),
                "new_workspaces":cursor}
    for i,(rid,sess,ep) in enumerate(rows):
        require(sess==session,"continuation foreign episode")
        grant=e["prior_grant"] if i<prior else app._grant
        rr,sha=_receipt(db,session,ep,app._chain[-1][0],app._plan,grant,app._bases)
        episodes.append([rid,ep,sha])
        for a in rr["serial_causal"]["attempts"]:
            scope=a["scope"]
            require(scope not in seen and cursor<len(work) and work[cursor][1:]==(scope,a["workspace_sha256"]),
                    "continuation exact ordered workspace ancestry")
            seen.add(scope);cursor+=1
        if i+1==prior:
            b=boundary()
            require(b==e["prior_boundary"],"continuation exact prior receipt/workspace prefix")
            boundaries.append(b)
        if i>=prior:
            boundaries.append(boundary())
            suffix.append((ep,sha,_hash(rr["payload"])))
    require(cursor==len(work) and len(boundaries)==len(suffix)+1,"continuation unbound workspace")
    return boundaries,suffix


def _journal(app,*,pending=False):
    boundaries,suffix=_scan(app);db=app.live.db;session=app.session;e=app._continuation;pin=app._continuation_pin
    rows=db.execute("SELECT session,sequence,previous,record,sha FROM "+JOURNAL+" ORDER BY sequence LIMIT ?",
                    (MAX_CONTINUATION+2,)).fetchall()
    require(len(rows)==len(boundaries)-(1 if pending else 0) and len(rows)>=1,
            "continuation checkpoint/episode atomic journal")
    previous=e["prior_checkpoint_sha256"];pins=[]
    for i,(sess,n,prev,raw,sha) in enumerate(rows):
        expected=_checkpoint(e,pin,i,previous,boundaries[i],*(suffix[i-1] if i else (None,None,None)))
        require(sess==session and n==i and prev==previous and json.loads(raw)==expected and _hash(expected)==sha,
                "continuation checkpoint ancestry")
        pins.append(sha);previous=sha
    head=db.execute("SELECT session,sequence,sha FROM "+HEAD).fetchall()
    require(head==[(session,len(rows)-1,previous)],"continuation checkpoint head integrity")
    return boundaries,suffix,pins


class ContinuationApplication(PersistentSerialApplication):
    """One bounded rollover, same frozen head bases, atomic checkpoint suffix."""
    def __init__(self,live,original,audit,session,checkpoint,*,expected_continuation_sha256,
                 expected_checkpoint_sha256=None,_recovery=None,**opts):
        self._continuation_pin=expected_continuation_sha256
        self._continuation=_read_event(live.db,session,expected_continuation_sha256)
        e=self._continuation
        require(set(e)=={"contract","session","transition_sha256","population_sha256","prior_checkpoint_sha256",
                       "prior_checkpoint_journal_sha256","prior_boundary","prior_grant","prior_grant_sha256",
                       "grant","grant_sha256","weight_budget_bytes","learning_authorized"}
                and opts["grant"]==e["grant"] and opts["execution_grant_sha256"]==e["grant_sha256"]
                and opts["weight_budget_bytes"]==e["weight_budget_bytes"],"continuation exact grant and cap")
        transition,transition_pin,_,_=_event_row(live.db,session)
        t={"event":transition,"sha256":transition_pin}
        _grant(t,e["prior_grant"]);_grant(t,e["grant"])
        cp=_old_cp(live.db,session,e["prior_checkpoint_sha256"])
        prior=e["prior_boundary"]["new_episodes"]
        require(e["transition_sha256"]==transition_pin and e["population_sha256"]==transition["current"]
                and cp["event_sha256"]==transition_pin and cp["plan_sha256"]==transition["plan_sha256"]
                and cp["boundary"]==e["prior_boundary"] and cp["weight_budget_bytes"]==e["weight_budget_bytes"]
                and cp["execution_grant_sha256"]==e["prior_grant_sha256"]==_hash(e["prior_grant"])
                and prior==e["prior_grant"]["max_new_episodes"]
                and e["grant"]["oracle_id"]!=e["prior_grant"]["oracle_id"]
                and 1<=e["grant"]["max_new_episodes"]<=MAX_CONTINUATION
                and prior+e["grant"]["max_new_episodes"]<=MAX_TOTAL,"continuation prior exhausted authority")
        super().__init__(live,original,audit,session,checkpoint,_restore_pin=_MARKER,**opts)
        boundaries,suffix,pins=_journal(self)
        require(_recovery is _MARK or expected_checkpoint_sha256==pins[-1],
                "continuation stale checkpoint")
        self._current_pin=pins[-1]
        self._closed=False

    def _read_boundary(self):
        return _journal(self)[0][-1]

    def checkpoint(self):
        _idle(self.live)
        require(not self._closed,"continuation closed")
        boundaries,_,pins=_journal(self)
        require(boundaries[-1]==self._boundary and pins[-1]==self._current_pin,"continuation stale checkpoint")
        return self._current_pin

    def run(self,episode,payload,oracle,*,seed=0):
        _idle(self.live);identifier(episode)
        require(not self._closed and self._pop is not None and self.resources()["resident_bytes"]==self._required,
                "continuation explicit preparation required")
        self.checkpoint()
        require(self._boundary["new_episodes"]-self._continuation["prior_boundary"]["new_episodes"]<
                self._grant["max_new_episodes"],"continuation exhausted grant")
        p=list(payload);impulse=encode(self._pop._registry,p)
        g={"marker":_MARKER,"running":True,"closed":False,"episode":episode,"oracle_id":self._grant["oracle_id"],
           "budget":self._plan["episode_budget"],"continuation":self,"previous_checkpoint":self._current_pin}
        self._pop._runtime=g
        try:
            rr=self._pop.run(self.session,episode,impulse,p,oracle,oracle_id=g["oracle_id"],
                             seed=seed,learn=False,recall=True,member_budget=5,serial_budget=g["budget"])
        finally:
            g["running"]=False;g["closed"]=True
        boundaries,_,pins=_journal(self)
        require(pins[-1]==g["committed_checkpoint"] and boundaries[-1]["new_episodes"]==self._boundary["new_episodes"]+1,
                "continuation actual atomic commit")
        self._boundary=boundaries[-1];self._current_pin=pins[-1]
        r,sha=_receipt(self.live.db,self.session,episode,self._chain[-1][0],self._plan,self._grant,self._bases)
        require(r=={k:v for k,v in rr.items() if k!="historical"} and not rr["historical"],
                "continuation actual fresh receipt")
        return {"receipt":r,"receipt_sha256":sha,"checkpoint_sha256":self._current_pin}

    def replay(self,episode):
        self.checkpoint()
        db=self.live.db
        row=db.execute("SELECT rowid,receipt FROM social_episodes_v1 WHERE session=? AND episode=?",(self.session,episode)).fetchone()
        require(row is not None,"continuation replay missing")
        spec,_=historical(self._chain,json.loads(row[1]))
        if spec["credit_policy"]==PERSISTENT_POLICY:
            prior=_prefix_limits(self.original.db)[APPEND[0]]
            position=db.execute("SELECT COUNT(*) FROM social_episodes_v1 WHERE rowid>? AND rowid<=?",(prior,row[0])).fetchone()[0]
            grant=self._continuation["prior_grant"] if position<=self._continuation["prior_boundary"]["new_episodes"] else self._grant
            rr,sha=_receipt(db,self.session,episode,spec,self._plan,grant,self._bases)
        else:
            rr,sha=_episode(db,self.session,episode,spec)
        return {"receipt":rr,"receipt_sha256":sha,"historical":True}

    @classmethod
    def restore(cls,live,original,audit,session,checkpoint,*,expected_checkpoint_sha256,**opts):
        _hex(expected_checkpoint_sha256)
        return cls(live,original,audit,session,checkpoint,expected_checkpoint_sha256=expected_checkpoint_sha256,**opts)


def before_commit(pop,receipt):
    """Called ONLY inside the existing native serial episode transaction."""
    g=pop._runtime;app=g["continuation"]
    require(type(app) is ContinuationApplication and type(pop) is PersistentPopulation
            and app._pop is pop and pop.db.in_transaction and g["marker"] is _MARKER
            and g["running"] and not g["closed"] and not app._closed and g["episode"]==receipt["episode"],
            "continuation exact atomic caller")
    boundaries,suffix,pins=_journal(app,pending=True)
    require(pins[-1]==g["previous_checkpoint"]==app._current_pin and boundaries[-2]==app._boundary
            and suffix[-1]==(receipt["episode"],_hash(receipt),_hash(receipt["payload"])),
            "continuation compare-and-swap prior checkpoint")
    seq=len(pins);previous=pins[-1]
    cp=_checkpoint(app._continuation,app._continuation_pin,seq,previous,boundaries[-1],*suffix[-1])
    pin=_hash(cp);db=pop.db
    db.execute("INSERT INTO "+JOURNAL+" VALUES(?,?,?,?,?)",(app.session,seq,previous,_raw(cp),pin))
    changed=db.execute("UPDATE "+HEAD+" SET sequence=?,sha=? WHERE session=? AND sequence=? AND sha=?",
                       (seq,pin,app.session,seq-1,previous))
    require(changed.rowcount==1 and _journal(app)[2][-1]==pin,"continuation atomic checkpoint head")
    g["committed_checkpoint"]=pin


def recover_one(live,original,audit,session,checkpoint,*,expected_previous_checkpoint_sha256,
                intended_episode,intended_payload_sha256,**opts):
    """Explicit read-only recovery of exactly one committed intended episode.

    Does not rerun work, accept a multi-step unpinned tail, or allocate models.
    Caller must independently persist its intent and last checkpoint pin.
    """
    _hex(expected_previous_checkpoint_sha256);_hex(intended_payload_sha256);identifier(intended_episode)
    app=ContinuationApplication(live,original,audit,session,checkpoint,_recovery=_MARK,**opts)
    _,suffix,pins=_journal(app)
    require(len(pins)>=2 and pins[-2]==expected_previous_checkpoint_sha256
            and suffix[-1][0]==intended_episode and suffix[-1][2]==intended_payload_sha256,
            "continuation recovery exact one intended episode")
    return {"checkpoint_sha256":pins[-1],"receipt_sha256":suffix[-1][1],"episode":intended_episode,
            "native_allocations":0,"rerun":False}
