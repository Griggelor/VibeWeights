"""Frozen native execution on the admitted six-owner revision.

Separate exact execution grant, immutable admitted baseline, same original
session. Only receipt/workspace suffixes and the atomic checkpoint journal
may grow. The actual acquisition store and all inherited head ancestry
remain untouched. No new learning, exploration, or topology changes.
"""
import hashlib,json
from collections import Counter
from pathlib import Path
import torch

from .abi import ContractError
from .qwen3_fragments import _hash,_hex
from .environment import identifier
from .managed_serial_application import _idle
from .serial_persistent_revision import _raw,_quote,MAX_ROWS,MAX_BYTES
from .serial_persistent_runtime import _head_pin
from .serial_six_admission import SixAdmission
from .serial_second_peer import SecondSkillPeer,NEW_OWNER,full_subset_plan
from .serial_assimilation import AcquiredReadoutPeer
from .social_serial_context import ContextGraphPeer,ContextWspPeer
from .social_serial import SIX_PERSISTENT_POLICY,require,normalize_budget,verify_history
from .social_learning import SocialPopulation
from .serial_perception_migration import encode
from . import social_revisions
from .social_selection import residency_snapshot

CONTRACT="serial-six-persistent-execution-v1"
MAX_SEGMENT=16
EVENT="serial_six_runtime_grant_v1"
JOURNAL="serial_six_runtime_checkpoints_v1"
HEAD="serial_six_runtime_head_v1"
APPEND=("social_episodes_v1","serial_workspace_receipts_v1")
SCHEMA={
EVENT:"CREATE TABLE "+EVENT+"(session TEXT PRIMARY KEY,record TEXT NOT NULL,sha TEXT NOT NULL)",
JOURNAL:"CREATE TABLE "+JOURNAL+"(session TEXT NOT NULL,sequence INTEGER NOT NULL,record TEXT NOT NULL,sha TEXT NOT NULL,PRIMARY KEY(session,sequence))",
HEAD:"CREATE TABLE "+HEAD+"(session TEXT PRIMARY KEY,sequence INTEGER NOT NULL,sha TEXT NOT NULL)"}
_MARKER=object()


def prefix_limits(db):
    return {t:db.execute("SELECT COALESCE(MAX(rowid),0) FROM "+t).fetchone()[0] for t in APPEND}


def baseline_guard(db,*,limits=None,extension_schema=None):
    extension_schema=SCHEMA if extension_schema is None else extension_schema
    """Cover every original schema object and row, including admission CAS."""
    h=hashlib.sha256();count=size=0
    def add(v):
        nonlocal size
        raw=_raw(v).encode("utf-8");size+=len(raw);require(size<=MAX_BYTES,"six runtime byte cap")
        h.update(len(raw).to_bytes(8,"big"));h.update(raw)
    for kind,name,table,sql in db.execute("SELECT type,name,tbl_name,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name"):
        if name in extension_schema:
            require(limits is not None and kind=="table" and table==name and sql==extension_schema[name],
                    "six runtime exact extension schema")
            continue
        add([kind,name,table,sql])
        if kind!="table":continue
        rowid="WITHOUT ROWID" not in sql.upper();params=()
        q=("SELECT rowid,* FROM " if rowid else "SELECT * FROM ")+_quote(name)
        if limits is not None and name in limits:
            require(rowid,"six runtime append schema");q+=" WHERE rowid<=?";params=(limits[name],)
        cols=[r[1] for r in db.execute("PRAGMA table_info("+_quote(name)+")")]
        q+=" ORDER BY "+("rowid" if rowid else ",".join(_quote(c) for c in cols))
        for row in db.execute(q,params):
            count+=1;require(count<=MAX_ROWS,"six runtime row cap")
            add([{"blob":v.hex()} if isinstance(v,bytes) else v for v in row])
    return {"sha256":h.hexdigest(),"rows":count,"bytes":size}


def schedule_for(rows):
    require(type(rows) is list and 1<=len(rows)<=MAX_SEGMENT,"six runtime schedule bound")
    out=[]
    for r in rows:
        require(set(r)=={"episode","payload","seed"} and type(r["payload"]) is list
                and type(r["seed"]) is int and 0<=r["seed"]<2**63,"six runtime schedule row")
        identifier(r["episode"])
        out.append({"episode":r["episode"],"payload_sha256":_hash(r["payload"]),"seed":r["seed"]})
    require(len({r["episode"] for r in out})==len(out),"six runtime unique episode names")
    return out


def grant_for(admission,rows,*,authority_sha256,verifier_sha256,oracle_id):
    require(type(admission) is SixAdmission,"six runtime exact admitted source")
    admission._check();_hex(authority_sha256);_hex(verifier_sha256);identifier(oracle_id)
    e=admission.event;app=admission.view.app;registry=admission.view.event["registry"]
    require(app.resources()["resident_bytes"]==0 and app._pop is None,"six runtime cold admission")
    schedule=schedule_for(rows)
    for r in rows:
        encode(registry,r["payload"])
        require(admission.live.db.execute("SELECT 1 FROM social_episodes_v1 WHERE session=? AND episode=?",
                    (e["session"],r["episode"])).fetchone() is None,"six runtime unused episode name")
    stage=admission.experiment.record
    return {"contract":CONTRACT,"session":e["session"],"admission_sha256":admission.pin,
            "population_sha256":e["current"],"heads_sha256":e["heads_sha256"],
            "experiment_checkpoint_sha256":e["experiment_checkpoint_sha256"],
            "baseline_guard":baseline_guard(admission.live.db),"registry":registry,
            "impulse_sha256":e["spec"]["impulse_source_sha256"],"owners":e["spec"]["cores"],
            "authority_sha256":authority_sha256,"verifier_sha256":verifier_sha256,"oracle_id":oracle_id,
            "budget":normalize_budget(stage["budget"]),"weight_budget_bytes":1048576,
            "required_bytes":891496,"schedule":schedule,"learning_authorized":False}


def validate_population(pop):
    require(type(pop) is SixPersistentPopulation and pop.width==32 and pop.output_width==1
            and Counter(type(p) for p in pop.cores.values())==Counter({
            ContextGraphPeer:1,ContextWspPeer:3,AcquiredReadoutPeer:1,SecondSkillPeer:1})
            and type(pop.cores.get(NEW_OWNER)) is SecondSkillPeer,"six runtime exact qualified population")
    receivers=[p for p in pop.cores.values() if type(p) is ContextWspPeer]
    require(len({id(p.receiver) for p in receivers})==len({id(p.bridge) for p in receivers})==3,
            "six runtime independent receivers")


def require_prepared(pop,session,episode,impulse,payload,oracle_id,budget,learn,shots,empty_shots,
                     all_active,intervention,exclusions,member_budget,recall,shot_recall,failure_shots,invite_budget,seed):
    g=pop._gate if type(pop) is SixPersistentPopulation else None
    require(g is not None and g["marker"] is _MARKER and g["running"] and pop.app.pop is pop
            and session==pop.app.session and episode==g["episode"] and _hash(list(payload))==g["payload_sha256"]
            and oracle_id==pop.app.grant["oracle_id"] and budget==pop.app.grant["budget"] and seed==g["seed"]
            and learn is g.get("learn",False) and not shots and not empty_shots and not all_active and intervention is None and exclusions is None
            and member_budget==6 and recall is True and not shot_recall and not failure_shots and invite_budget==128
            and list(impulse)==encode(pop.app.grant["registry"],payload),
            "six runtime explicit frozen execution grant")


def require_residency(pop,state):
    require(type(pop) is SixPersistentPopulation and state==pop.app.residency and state is not None
            and not state["archived"] and not state["important"],"six runtime exact inherited residency")


class SixPersistentPopulation(SocialPopulation):
    def __init__(self,host,peers,app):
        self.app=app;self._gate=None
        super().__init__(host,peers,width=32,credit_policy=SIX_PERSISTENT_POLICY,
                         impulse_source_sha256=app.grant["impulse_sha256"])
        require(self.spec==app.admission.event["spec"] and self.identities==app.grant["owners"],
                "six runtime exact admitted material identities")

    def _bind(self,session):
        require(session==self.app.session and social_revisions.history(self.db,session)==self.app.chain,
                "six runtime exact persistent revision chain")
        return self.app.chain

    def _head(self,session,owner,peer):
        require(session==self.app.session and (owner,peer) in self.app.bases,"six runtime exact imported head")
        w,r,h,_=getattr(self.app,'current_heads',self.app.bases)[owner,peer]
        return torch.tensor(w,dtype=torch.float32),r,h

    def _update(self,*args,**kwargs):
        from .serial_six_plasticity import SixPlasticity,stage_update
        if type(self.app) is SixPlasticity:return stage_update(self,*args,**kwargs)
        raise ContractError("six runtime frozen imported heads")


def _checkpoint(grant,pin,seq,previous,episode=None,receipt=None,payload=None):
    return {"contract":"serial-six-runtime-checkpoint-v1","grant_sha256":pin,"sequence":seq,
            "previous_sha256":previous,"population_sha256":grant["population_sha256"],
            "heads_sha256":grant["heads_sha256"],"episode":episode,"receipt_sha256":receipt,"payload_sha256":payload}


class SixRuntime:
    """Explicit cold restore; callers retain the external checkpoint pin."""
    def __init__(self,live,admission,rows,grant,*,expected_grant_sha256,verifier_sha256,verifier,
                 expected_checkpoint_sha256=None):
        _idle(live);_hex(expected_grant_sha256);_hex(verifier_sha256)
        require(type(admission) is SixAdmission and callable(verifier) and _hash(grant)==expected_grant_sha256
                and grant==grant_for(admission,rows,authority_sha256=grant["authority_sha256"],
                           verifier_sha256=verifier_sha256,oracle_id=grant["oracle_id"]),
                "six runtime exact external grant")
        self.live=live;self.admission=admission;self.grant=grant;self.pin=expected_grant_sha256
        self.session=grant["session"];self.verifier=verifier;self.rows=rows
        self.pop=None;self.peer=None;self.bases=dict(admission.bases)
        self.chain=social_revisions.history(admission.live.db,self.session)
        self.residency=residency_snapshot(admission.live.db,self.session,self.chain)
        hosts=(live,admission.live,admission.view.live,admission.view.app.live,admission.view.app.prior.live,
               admission.view.app.original,admission.view.app.audit,admission.experiment.host)
        paths=[h.db.execute("PRAGMA database_list").fetchone()[2] for h in hosts]
        require(all(paths) and len({Path(p).resolve() for p in paths})==len(paths),"six runtime independent working store")
        self.limits=prefix_limits(admission.live.db);db=live.db
        if expected_checkpoint_sha256 is None:
            require(baseline_guard(db)==grant["baseline_guard"],"six runtime exact unextended admitted copy")
            db.execute("BEGIN IMMEDIATE")
            try:
                require(baseline_guard(db)==grant["baseline_guard"],"six runtime stale initial copy")
                for sql in SCHEMA.values():db.execute(sql)
                db.execute("INSERT INTO "+EVENT+" VALUES(?,?,?)",(self.session,_raw(grant),self.pin))
                cp=_checkpoint(grant,self.pin,0,admission.pin);h=_hash(cp)
                db.execute("INSERT INTO "+JOURNAL+" VALUES(?,?,?,?)",(self.session,0,_raw(cp),h))
                db.execute("INSERT INTO "+HEAD+" VALUES(?,?,?)",(self.session,0,h))
                db.commit()
            except BaseException:db.rollback();raise
        else:_hex(expected_checkpoint_sha256)
        self._current=self._scan()[0][-1]
        require(expected_checkpoint_sha256 is None or self._current==expected_checkpoint_sha256,
                "six runtime exact external checkpoint")

    def _scan(self,*,pending=False):
        db=self.live.db;e=self.grant
        self.admission._check()
        require(baseline_guard(self.admission.live.db)==baseline_guard(db,limits=self.limits)==e["baseline_guard"]
                and _head_pin(self.bases)==e["heads_sha256"] and social_revisions.history(db,self.session)==self.chain,
                "six runtime exact immutable admitted history")
        require(db.execute("SELECT session,record,sha FROM "+EVENT).fetchall()==[(self.session,_raw(e),self.pin)],
                "six runtime exact grant journal")
        rows=db.execute("SELECT session,episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE rowid>? ORDER BY rowid LIMIT ?",
                        (self.limits[APPEND[0]],MAX_SEGMENT+1)).fetchall()
        works=db.execute("SELECT scope,sha FROM serial_workspace_receipts_v1 WHERE rowid>? ORDER BY rowid LIMIT ?",
                         (self.limits[APPEND[1]],MAX_SEGMENT*64+1)).fetchall()
        journal=db.execute("SELECT session,sequence,record,sha FROM "+JOURNAL+" ORDER BY sequence LIMIT ?",
                           (MAX_SEGMENT+2,)).fetchall()
        require(len(rows)<=len(e["schedule"]) and len(works)<=MAX_SEGMENT*64
                and len(journal)==len(rows)+1-int(pending) and len(journal)>=1,"six runtime bounded atomic suffix")
        cp=_checkpoint(e,self.pin,0,self.admission.pin);previous=_hash(cp)
        require(journal[0]==(self.session,0,_raw(cp),previous),"six runtime genesis")
        pins=[previous];receipts=[];seen=[]
        head_pin=_hash([[o,p,r,h] for (o,p),(w,r,h,a) in sorted(self.bases.items())])
        for i,(session,ep,spec_sha,raw,rpin) in enumerate(rows):
            r=json.loads(raw);s=e["schedule"][i];payload=r["payload"];z=encode(e["registry"],payload)
            spec={"population":self.chain[-1][0],"impulse":z,"payload":payload,"oracle":e["oracle_id"],
                  "shots":0,"seed":s["seed"],"learn":False,"recall":True,"all_active":False,
                  "member_budget":6,"invite_budget":128,"serial_budget":e["budget"],"residency":self.residency}
            serial=r["serial_causal"]
            scores={o:float(torch.tensor(self.bases[o,""][0],dtype=torch.float32)@torch.tensor(z,dtype=torch.float32))
                    for o in sorted(e["owners"])}
            require(session==self.session==r["session"] and ep==s["episode"]==r["episode"]
                    and _hash(payload)==s["payload_sha256"] and _hash(r)==rpin and r["spec_sha256"]==spec_sha==_hash(spec)
                    and r["population_sha256"]==e["population_sha256"] and r["oracle_id"]==e["oracle_id"]
                    and r["impulse"]==z and r["scores"]==scores and r["self_activated"]==sorted(o for o,v in scores.items() if v>.35)
                    and not r["updates"] and not r["shot_ids"] and serial["initial_heads_sha256"]==head_pin
                    and r["residency"]==self.residency and serial["budget"]==e["budget"]
                    and all(serial["actual"][k]<=serial["planned"][k]<=e["budget"][k] for k in serial["actual"]),
                    "six runtime exact frozen native receipt")
            verify_history(db,r,SIX_PERSISTENT_POLICY,population_spec=self.chain[-1][0])
            oracle=self.verifier(ep,payload)
            for a in serial["attempts"]:
                ok,u=oracle(tuple(a["candidate"]));valid=all(v in (-1.,0.,1.) for v in a["candidate"]) and any(a["candidate"])
                require(a["assessment"]=={"verified":bool(ok and valid),"utility":float(u)},"six runtime independent historical verifier")
                seen.append((a["scope"],a["workspace_sha256"]))
            receipts.append((ep,rpin,s["payload_sha256"]))
            if pending and i==len(rows)-1:break
            cp=_checkpoint(e,self.pin,i+1,previous,*receipts[-1]);previous=_hash(cp)
            require(journal[i+1]==(session,i+1,_raw(cp),previous),"six runtime exact checkpoint ancestry")
            pins.append(previous)
        require(seen==works and len({s for s,_ in seen})==len(seen),"six runtime exact appended workspace coverage")
        require(db.execute("SELECT session,sequence,sha FROM "+HEAD).fetchall()==[(self.session,len(pins)-1,pins[-1])],
                "six runtime exact checkpoint head")
        return pins,receipts

    def checkpoint(self):
        _idle(self.live);pin=self._scan()[0][-1]
        require(pin==self._current,"six runtime stale checkpoint")
        return pin

    def resources(self):
        app=self.admission.view.app
        child=0 if self.peer is None else sum(t.numel()*t.element_size() for t in self.peer.child.t.values())
        return {"resident_bytes":app.resources()["resident_bytes"]+child,"required_bytes":self.grant["required_bytes"]}

    def prepare(self,peer):
        self.checkpoint();require(self.pop is None and self.peer is None and type(peer) is SecondSkillPeer
                and peer.id==NEW_OWNER and peer.artifact_sha256==self.grant["owners"][NEW_OWNER],"six runtime exact new peer")
        app=self.admission.view.app;self.peer=peer
        try:
            require(app.prepare()["resident_bytes"]==792212,"six runtime actual old materials")
            peer.ready()
            self.pop=SixPersistentPopulation(self.live,[*app._pop.cores.values(),peer],self)
            require(self.resources()["resident_bytes"]==self.grant["required_bytes"]<=self.grant["weight_budget_bytes"],
                    "six runtime actual six owned materials")
            for r in self.rows:
                cost=full_subset_plan(self.pop.cores,r["payload"])
                require(all(v<=self.grant["budget"][k] for k,v in cost.items()),"six runtime full intervention budget")
            return self.resources()
        except BaseException:
            self._release();raise

    def _release(self):
        app=self.admission.view.app
        app._release_material()
        if self.peer is not None:self.peer.child.t.clear()
        self.pop=None;self.peer=None

    def release(self):
        try:self.checkpoint()
        finally:self._release()
        return self.resources()

    def run(self,episode,payload):
        self.checkpoint();pins,receipts=self._scan()
        require(self.pop is not None and self.resources()["resident_bytes"]==self.grant["required_bytes"]
                and len(receipts)<len(self.rows),"six runtime prepared unexhausted grant")
        s=self.grant["schedule"][len(receipts)]
        require(episode==s["episode"] and _hash(payload)==s["payload_sha256"],"six runtime exact next input")
        oracle=self.verifier(episode,payload)
        g={"marker":_MARKER,"running":True,**s,"previous":self._current}
        self.pop._gate=g
        try:
            r=self.pop.run(self.session,episode,encode(self.grant["registry"],payload),payload,oracle,
                    oracle_id=self.grant["oracle_id"],seed=s["seed"],learn=False,recall=True,
                    member_budget=6,serial_budget=self.grant["budget"])
        finally:g["running"]=False;self.pop._gate=None
        require(not r["historical"] and self._scan()[0][-1]==g["committed"],"six runtime actual atomic commit")
        self._current=g["committed"]
        return r

    def replay(self,episode):
        self.checkpoint()
        row=self.live.db.execute("SELECT receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",(self.session,episode)).fetchone()
        require(row is not None,"six runtime replay missing")
        r=json.loads(row[0]);require(_hash(r)==row[1],"six runtime replay digest")
        return {"receipt":r,"receipt_sha256":row[1],"historical":True}


def before_commit(pop,receipt):
    from .serial_six_plasticity import SixPlasticity,commit_step
    if type(pop.app) is SixPlasticity:return commit_step(pop,receipt)
    app=pop.app;g=pop._gate
    require(type(pop) is SixPersistentPopulation and app.pop is pop and pop.db.in_transaction and g is not None
            and g["marker"] is _MARKER and g["running"] and g["episode"]==receipt["episode"],
            "six runtime exact atomic caller")
    pins,rows=app._scan(pending=True)
    require(pins[-1]==g["previous"]==app._current and rows[-1]==(receipt["episode"],_hash(receipt),g["payload_sha256"]),
            "six runtime compare and swap prior checkpoint")
    cp=_checkpoint(app.grant,app.pin,len(pins),pins[-1],*rows[-1]);h=_hash(cp)
    db=pop.db;db.execute("INSERT INTO "+JOURNAL+" VALUES(?,?,?,?)",(app.session,len(pins),_raw(cp),h))
    cur=db.execute("UPDATE "+HEAD+" SET sequence=?,sha=? WHERE session=? AND sequence=? AND sha=?",
                   (len(pins),h,app.session,len(pins)-1,pins[-1]))
    require(cur.rowcount==1 and app._scan()[0][-1]==h,"six runtime atomic checkpoint")
    g["committed"]=h
