"""Bounded paired learning continuation on an actual exhausted six-owner runtime.

The old six-runtime grant and checkpoint remain immutable. All social SGD
is journaled separately with actual predecessor and base lineage. Both
acquired owners may learn locally; old four owners and all neural tensors
are frozen. No admission, new perception, or unrestricted rollover.
"""
import json
from pathlib import Path
import torch
from .abi import ContractError
from .qwen3_fragments import _hash,_hex
from .environment import identifier
from .managed_serial_application import _idle
from .serial_persistent_revision import _raw
from .serial_persistent_runtime import _head_pin
from .serial_perception_migration import encode
from .serial_persistent_learning import targets
from .serial_six_runtime import (SixRuntime,SixPersistentPopulation,_MARKER,baseline_guard,
                                 prefix_limits,APPEND)
from .social_serial import SIX_PERSISTENT_POLICY,require,verify_history
from . import social_revisions

CONTRACT="serial-six-plasticity-segment-v1"
STEP="serial-six-plasticity-head-step-v1"
EVENT="serial_six_plasticity_grant_v1"
JOURNAL="serial_six_plasticity_checkpoints_v1"
HEAD="serial_six_plasticity_head_v1"
STEPS="serial_six_plasticity_steps_v1"
SCHEMA={
EVENT:"CREATE TABLE "+event_table+"(session TEXT PRIMARY KEY,record TEXT NOT NULL,sha TEXT NOT NULL)",
JOURNAL:"CREATE TABLE "+journal_table+"(session TEXT NOT NULL,sequence INTEGER NOT NULL,record TEXT NOT NULL,sha TEXT NOT NULL,PRIMARY KEY(session,sequence))",
HEAD:"CREATE TABLE "+head_table+"(session TEXT PRIMARY KEY,sequence INTEGER NOT NULL,sha TEXT NOT NULL)",
STEPS:"CREATE TABLE "+steps_table+"(session TEXT NOT NULL,owner TEXT NOT NULL,peer TEXT NOT NULL,revision INTEGER NOT NULL,episode TEXT NOT NULL,record TEXT NOT NULL,sha TEXT NOT NULL,PRIMARY KEY(session,owner,peer,revision))"}
MUTABLE=("learned","learned-second")
MAX_SEGMENT=208
MAX_STEPS=104*12


def schedule_for(rows,mode):
    require(mode in ("plastic","frozen") and type(rows) is list and len(rows)==MAX_SEGMENT,
            "six plasticity exact matched segment size")
    out=[]
    for i,r in enumerate(rows):
        require(set(r)=={"episode","payload","seed"} and type(r["payload"]) is list
                and type(r["seed"]) is int and 0<=r["seed"]<2**63,"six plasticity schedule schema")
        identifier(r["episode"])
        out.append({"episode":r["episode"],"payload_sha256":_hash(r["payload"]),
                    "seed":r["seed"],"learn":mode=="plastic" and i<104})
    require(len({r["episode"] for r in out})==MAX_SEGMENT,"six plasticity unique scheduled names")
    return out


def plan_segment(prior,rows,*,mode,expected_prior_checkpoint_sha256,authority_sha256,verifier_sha256,oracle_id):
    require(type(prior) is SixRuntime and prior.pop is None and prior.peer is None
            and prior.resources()["resident_bytes"]==0,"six plasticity exact cold prior runtime")
    for h in (expected_prior_checkpoint_sha256,authority_sha256,verifier_sha256):_hex(h)
    identifier(oracle_id);_idle(prior.live)
    pins,receipts=prior._scan()
    require(prior.checkpoint()==expected_prior_checkpoint_sha256==pins[-1]
            and len(receipts)==len(prior.grant["schedule"])==6 and oracle_id!=prior.grant["oracle_id"],
            "six plasticity exact exhausted diagnostic checkpoint")
    schedule=schedule_for(rows,mode)
    for r in rows:
        encode(prior.grant["registry"],r["payload"])
        require(prior.live.db.execute("SELECT 1 FROM social_episodes_v1 WHERE session=? AND episode=?",
                    (prior.session,r["episode"])).fetchone() is None,"six plasticity unused episode name")
    return {**prior.grant,"contract":CONTRACT,"mode":mode,"prior_grant_sha256":prior.pin,
            "prior_checkpoint_sha256":expected_prior_checkpoint_sha256,
            "baseline_guard":baseline_guard(prior.live.db,extension_schema={}),
            "authority_sha256":authority_sha256,"verifier_sha256":verifier_sha256,"oracle_id":oracle_id,
            "schedule":schedule,"learning_authorized":mode=="plastic",
            "mutable_owners":list(MUTABLE) if mode=="plastic" else [],
            "max_head_updates":MAX_STEPS if mode=="plastic" else 0}


def step_record(grant,pin,previous,episode,key,base,current,impulse,reward):
    owner,peer=key;w,rev,sha,origin=current
    require(owner in grant["mutable_owners"] and type(rev) is int and rev>=0
            and len(w)==32 and len(impulse)==32 and all(v in (0.,1.) for v in impulse)
            and sum(impulse)==1. and type(reward) in (float,int) and reward in (-1.,0.,1.),
            "six plasticity bounded actual local step")
    x=torch.tensor(impulse,dtype=torch.float32);old=torch.tensor(w,dtype=torch.float32)
    before=float(old@x);lr=.15 if not peer else .2;new=old+lr*(reward-before)*x
    require(torch.isfinite(new).all(),"six plasticity finite local step")
    row={"contract":STEP,"session":grant["session"],"grant_sha256":pin,"previous_checkpoint_sha256":previous,
         "episode":episode,"owner":owner,"peer":peer,"revision":rev+1,"previous_sha256":sha,
         "base_sha256":base[2],"base_origin":base[3],"base_weights_sha256":_hash(list(base[0])),
         "impulse_sha256":_hash(impulse),"reward":float(reward),"lr":lr,"before":before,
         "after":float(new@x),"weights":new.tolist()}
    h=_hash(row)
    update={"owner":owner,"peer":peer,"revision":rev+1,"sha256":h,"reward":float(reward),
            "before":before,"after":float(new@x)}
    return row,update,(tuple(new.tolist()),rev+1,h,STEP)


def cp_record(app,seq,previous,heads,episode=None,receipt=None,updates=()):
    return {"contract":"serial-six-plasticity-checkpoint-v1","grant_sha256":app.pin,"sequence":seq,
            "previous_sha256":previous,"population_sha256":app.grant["population_sha256"],
            "heads_sha256":_head_pin(heads),"episode":episode,"receipt_sha256":receipt,"updates_sha256":_hash(list(updates))}


class SixPlasticity(SixRuntime):
    """Reuse exact six-owner material lifecycle, but separate segment journal."""
    tables=(EVENT,JOURNAL,HEAD,STEPS)
    extension_schema=SCHEMA
    def __init__(self,live,prior,rows,grant,*,expected_grant_sha256,verifier_sha256,verifier,expected_checkpoint_sha256=None):
        _idle(live);_hex(expected_grant_sha256)
        require(type(prior) is SixRuntime and callable(verifier) and _hash(grant)==expected_grant_sha256
                and grant==plan_segment(prior,rows,mode=grant["mode"],
                    expected_prior_checkpoint_sha256=grant["prior_checkpoint_sha256"],authority_sha256=grant["authority_sha256"],
                    verifier_sha256=verifier_sha256,oracle_id=grant["oracle_id"]),"six plasticity exact external segment grant")
        self._initialize(live,prior,rows,grant,expected_grant_sha256,verifier,expected_checkpoint_sha256,
                         bases=prior.bases,ancestors=(prior.live,))

    def _initialize(self,live,prior,rows,grant,expected_grant_sha256,verifier,expected_checkpoint_sha256,*,bases,ancestors,recovery=None):
        event_table,journal_table,head_table,steps_table=self.tables
        self.live=live;self.prior=prior;self.admission=prior.admission;self.rows=rows
        self.grant=grant;self.pin=expected_grant_sha256;self.session=prior.session;self.verifier=verifier
        self.pop=None;self.peer=None;self.bases=dict(bases);self.chain=prior.chain;self.residency=prior.residency
        hosts=(live,*ancestors,self.admission.live,self.admission.view.live,self.admission.view.app.live,
               self.admission.view.app.prior.live,self.admission.view.app.original,self.admission.view.app.audit,self.admission.experiment.host)
        paths=[h.db.execute("PRAGMA database_list").fetchone()[2] for h in hosts]
        require(all(paths) and len({Path(p).resolve() for p in paths})==len(paths) and len({id(h.db) for h in hosts})==len(hosts),"six plasticity independent working store")
        self.limits=prefix_limits(prior.live.db);db=live.db
        if expected_checkpoint_sha256 is None:
            require(baseline_guard(db,extension_schema={})==grant["baseline_guard"],"six plasticity exact prior copy")
            db.execute("BEGIN IMMEDIATE")
            try:
                require(baseline_guard(db,extension_schema={})==grant["baseline_guard"],"six plasticity stale initial copy")
                for sql in self.extension_schema.values():db.execute(sql)
                db.execute("INSERT INTO "+event_table+" VALUES(?,?,?)",(self.session,_raw(grant),self.pin))
                cp=cp_record(self,0,grant["prior_checkpoint_sha256"],self.bases);h=_hash(cp)
                db.execute("INSERT INTO "+journal_table+" VALUES(?,?,?,?)",(self.session,0,_raw(cp),h))
                db.execute("INSERT INTO "+head_table+" VALUES(?,?,?)",(self.session,0,h));db.commit()
            except BaseException:db.rollback();raise
        else:_hex(expected_checkpoint_sha256)
        pins,receipts,heads,_,steps=self._scan_segment()
        self._current=pins[-1];self.current_heads=heads;self.count=len(receipts);self.steps=steps
        if recovery is None:
            require(expected_checkpoint_sha256 is None or self._current==expected_checkpoint_sha256,
                    "six plasticity exact external checkpoint")
        else:
            require(len(pins)>=2 and pins[-2]==expected_checkpoint_sha256
                    and receipts[-1][0]==recovery[0] and receipts[-1][2]==recovery[1],
                    "six continuation exact one-step recovery intent")

    def _scan_segment(self,*,pending=False):
        db=self.live.db;e=self.grant
        event_table,journal_table,head_table,steps_table=self.tables
        n=len(e["schedule"])
        self.prior.checkpoint()
        require(baseline_guard(self.prior.live.db,extension_schema={})==
                baseline_guard(db,limits=self.limits,extension_schema=self.extension_schema)==e["baseline_guard"]
                and _head_pin(self.bases)==e["heads_sha256"] and social_revisions.history(db,self.session)==self.chain,
                "six plasticity complete immutable prior history")
        require(db.execute("SELECT session,record,sha FROM "+event_table).fetchall()==[(self.session,_raw(e),self.pin)]
                and _hash(e)==self.pin,"six plasticity exact grant journal")
        rows=db.execute("SELECT session,episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE rowid>? ORDER BY rowid LIMIT ?",
                        (self.limits[APPEND[0]],n+1)).fetchall()
        works=db.execute("SELECT scope,sha FROM serial_workspace_receipts_v1 WHERE rowid>? ORDER BY rowid LIMIT ?",
                         (self.limits[APPEND[1]],n*64+1)).fetchall()
        stored=db.execute("SELECT session,owner,peer,revision,episode,record,sha FROM "+steps_table+
                          " ORDER BY rowid LIMIT ?",(MAX_STEPS+1,)).fetchall()
        journal=db.execute("SELECT session,sequence,record,sha FROM "+journal_table+" ORDER BY sequence LIMIT ?",
                           (n+2,)).fetchall()
        require(len(rows)<=n and len(works)<=n*64 and len(stored)<=e["max_head_updates"]
                and len(journal)==len(rows)+1-int(pending) and len(journal)>=1,"six plasticity bounded suffix")
        current=dict(self.bases);cp=cp_record(self,0,e["prior_checkpoint_sha256"],current);previous=_hash(cp)
        require(journal[0]==(self.session,0,_raw(cp),previous),"six plasticity genesis")
        pins=[previous];receipts=[];seen=[];steps=[]
        for i,(session,ep,spec_sha,raw,rpin) in enumerate(rows):
            r=json.loads(raw);s=e["schedule"][i];payload=r["payload"];z=encode(e["registry"],payload)
            spec={"population":self.chain[-1][0],"impulse":z,"payload":payload,"oracle":e["oracle_id"],
                  "shots":0,"seed":s["seed"],"learn":s["learn"],"recall":True,"all_active":False,
                  "member_budget":6,"invite_budget":128,"serial_budget":e["budget"],"residency":self.residency}
            serial=r["serial_causal"];head_pin=_hash([[o,p,v[1],v[2]] for (o,p),v in sorted(current.items())])
            scores={o:float(torch.tensor(current[o,""][0],dtype=torch.float32)@torch.tensor(z,dtype=torch.float32))
                    for o in sorted(e["owners"])}
            require(session==self.session==r["session"] and ep==s["episode"]==r["episode"]
                    and _hash(payload)==s["payload_sha256"] and _hash(r)==rpin and r["spec_sha256"]==spec_sha==_hash(spec)
                    and r["population_sha256"]==e["population_sha256"] and r["oracle_id"]==e["oracle_id"]
                    and r["impulse"]==z and r["scores"]==scores and r["self_activated"]==sorted(o for o,v in scores.items() if v>.35)
                    and not r["shot_ids"] and serial["initial_heads_sha256"]==head_pin
                    and r["residency"]==self.residency and serial["budget"]==e["budget"],
                    "six plasticity exact native receipt")
            verify_history(db,r,SIX_PERSISTENT_POLICY,population_spec=self.chain[-1][0])
            wanted=targets(r,set(e["owners"]),self.verifier(ep,payload),limit=6,mutable=tuple(e["mutable_owners"]))
            if not s["learn"]:wanted=[]
            updates=[]
            for key,reward in wanted:
                row,u,new=step_record(e,self.pin,previous,ep,key,self.bases[key],current[key],z,reward)
                current[key]=new;updates.append(u);steps.append((session,*key,row["revision"],ep,_raw(row),u["sha256"]))
            require(r["updates"]==updates,"six plasticity exact actual local SGD")
            seen.extend((a["scope"],a["workspace_sha256"]) for a in serial["attempts"])
            receipts.append((ep,rpin,s["payload_sha256"]))
            cp=cp_record(self,i+1,previous,current,ep,rpin,updates)
            if pending and i==len(rows)-1:break
            previous=_hash(cp)
            require(journal[i+1]==(session,i+1,_raw(cp),previous),"six plasticity checkpoint ancestry")
            pins.append(previous)
        require(seen==works and len({s for s,_ in seen})==len(seen) and steps==stored,
                "six plasticity exact workspace and local step coverage")
        require(db.execute("SELECT session,sequence,sha FROM "+head_table).fetchall()==[(self.session,len(pins)-1,pins[-1])],
                "six plasticity exact checkpoint head")
        return pins,receipts,current,cp,len(steps)

    def checkpoint(self):
        _idle(self.live);pins,receipts,heads,_,steps=self._scan_segment()
        require(pins[-1]==self._current and heads==self.current_heads and len(receipts)==self.count
                and steps==self.steps,"six plasticity stale checkpoint")
        return self._current

    def run(self,episode,payload):
        self.checkpoint()
        require(self.pop is not None and self.resources()["resident_bytes"]==self.grant["required_bytes"]
                and self.count<len(self.grant["schedule"]),"six plasticity prepared unexhausted grant")
        s=self.grant["schedule"][self.count]
        require(episode==s["episode"] and _hash(payload)==s["payload_sha256"],"six plasticity exact next input")
        g={"marker":_MARKER,"running":True,**s,"previous":self._current,"staged":[]};self.pop._gate=g
        try:
            r=self.pop.run(self.session,episode,encode(self.grant["registry"],payload),payload,self.verifier(episode,payload),
                    oracle_id=self.grant["oracle_id"],seed=s["seed"],learn=s["learn"],recall=True,
                    member_budget=6,serial_budget=self.grant["budget"])
        finally:g["running"]=False;self.pop._gate=None
        pins,receipts,heads,_,steps=self._scan_segment()
        require(not r["historical"] and pins[-1]==g["committed"] and len(receipts)==self.count+1,
                "six plasticity actual atomic commit")
        self._current=pins[-1];self.current_heads=heads;self.count=len(receipts);self.steps=steps
        return r


def is_learning_app(app):
    from .serial_six_continuation import SixContinuation
    return type(app) in (SixPlasticity,SixContinuation)


def locked_owners(pop):
    require(type(pop) is SixPersistentPopulation and is_learning_app(pop.app) and pop.app.pop is pop
            and pop._gate is not None and pop._gate["running"] and pop._gate["learn"]
            and pop.app.grant["learning_authorized"],"six persistent runtime frozen unless explicit plastic grant")
    return set(pop.cores)-set(pop.app.grant["mutable_owners"])


def stage_update(pop,session,episode,owner,peer,x,reward,lr):
    locked=locked_owners(pop);app=pop.app;g=pop._gate;key=(owner,peer)
    require(pop.db.in_transaction and session==app.session and episode==g["episode"] and owner not in locked
            and key in app.bases and lr==(.15 if not peer else .2)
            and all((r["owner"],r["peer"])!=key for r in g["staged"]),"six plasticity actual unique local update")
    row,u,_=step_record(app.grant,app.pin,g["previous"],episode,key,app.bases[key],app.current_heads[key],x.tolist(),reward)
    g["staged"].append(row);return u


def commit_step(pop,receipt):
    app=pop.app;g=pop._gate
    require(type(pop) is SixPersistentPopulation and is_learning_app(app) and app.pop is pop
            and pop.db.in_transaction and g["marker"] is _MARKER and g["running"] and g["episode"]==receipt["episode"],
            "six plasticity exact atomic caller")
    db=pop.db
    _,journal_table,head_table,steps_table=app.tables
    for row in g["staged"]:
        db.execute("INSERT INTO "+steps_table+" VALUES(?,?,?,?,?,?,?)",(app.session,row["owner"],row["peer"],
                   row["revision"],row["episode"],_raw(row),_hash(row)))
    pins,rows,_,cp,_=app._scan_segment(pending=True)
    require(pins[-1]==g["previous"]==app._current and rows[-1]==(receipt["episode"],_hash(receipt),g["payload_sha256"]),
            "six plasticity compare and swap prior checkpoint")
    h=_hash(cp);db.execute("INSERT INTO "+journal_table+" VALUES(?,?,?,?)",(app.session,len(pins),_raw(cp),h))
    cur=db.execute("UPDATE "+head_table+" SET sequence=?,sha=? WHERE session=? AND sequence=? AND sha=?",
                   (len(pins),h,app.session,len(pins)-1,pins[-1]))
    require(cur.rowcount==1 and app._scan_segment()[0][-1]==h,"six plasticity atomic checkpoint")
    g["committed"]=h
