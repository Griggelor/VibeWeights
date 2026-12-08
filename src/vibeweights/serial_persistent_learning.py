"""Bounded same-session online social-head learning after frozen continuation.

No new expert material is trained here. The original source heads and actual
independent audit head bases remain immutable. Only the added owner's observed
causal targets may continue a new, distinct, append-only FP32 head lineage.
The prior measured continuation is an independent read-only baseline; the
live store extends its exact rows, including all prior checkpoints and grants.
Exclusive trusted host; external pins are not signatures.
"""
import hashlib
import json
import math
from pathlib import Path

import torch

from .abi import ContractError
from .environment import identifier
from .managed_serial_application import _idle
from .qwen3_fragments import _hash, _hex
from .serial_persistent_revision import _raw, _quote, MAX_ROWS, MAX_BYTES, MAX_PROOF
from .serial_persistent_runtime import (PersistentSerialApplication, PersistentPopulation,
    _MARKER, _head_pin, _prefix_limits, APPEND, PERSISTENT_POLICY)
from .serial_persistent_continuation import ContinuationApplication
from .serial_perception_migration import encode
from .serial_assimilation import independent_activation
from .social_serial import require, verify_history, subsets, credit, METRICS
from .social_serial_context import activation_targets
from .social_serial_consent import pair_credit

CONTRACT="serial-persistent-online-head-learning-v1"
STEP="serial-persistent-head-step-v1"
CHECKPOINT="serial-persistent-learning-checkpoint-v1"
EVENT="serial_persistent_learning_events_v1"
STEPS="serial_persistent_learning_steps_v1"
JOURNAL="serial_persistent_learning_checkpoints_v1"
HEAD="serial_persistent_learning_heads_v1"
TABLES=(EVENT,STEPS,JOURNAL,HEAD)
MAX_SEGMENT=128
MAX_TOTAL=256
MAX_STEPS=MAX_SEGMENT*5
_RECOVER=object()


def _files(hosts):
    paths=[h.db.execute("PRAGMA database_list").fetchone()[2] for h in hosts]
    require(all(paths) and len({str(Path(p).resolve()) for p in paths})==len(paths)
            and len({id(h.db) for h in hosts})==len(paths),"learning independent file-backed stores")


def baseline_guard(db,*,prefix=None):
    """Cover every baseline table/row, including all previous proof journals."""
    h=hashlib.sha256();count=size=0
    def add(v):
        nonlocal size
        raw=_raw(v).encode("utf-8");size+=len(raw)
        require(size<=MAX_BYTES,"learning baseline byte bound")
        h.update(len(raw).to_bytes(8,"big"));h.update(raw)
    for name,schema in db.execute("SELECT name,sql FROM sqlite_master WHERE type='table' "
                                  "AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall():
        if name in TABLES:
            require(prefix is not None,"learning baseline cannot itself be a learning store")
            continue
        add([name,schema]);rowid="WITHOUT ROWID" not in schema.upper()
        sql=("SELECT rowid,* FROM " if rowid else "SELECT * FROM ")+_quote(name);args=()
        if prefix is not None and name in prefix:
            require(rowid and name in APPEND,"learning baseline append schema")
            sql+=" WHERE rowid<=?";args=(prefix[name],)
        columns=[r[1] for r in db.execute("PRAGMA table_info("+_quote(name)+")")]
        sql+=" ORDER BY "+("rowid" if rowid else ",".join(_quote(c) for c in columns))
        for row in db.execute(sql,args):
            count+=1;require(count<=MAX_ROWS,"learning baseline row bound")
            add([{"blob":v.hex()} if isinstance(v,bytes) else v for v in row])
    return {"sha256":h.hexdigest(),"rows":count,"bytes":size}


def schedule_for(rows):
    """Bind mode, identity, seed and numeric payload, not expected answers."""
    result=[]
    require(type(rows) is list and 2<=len(rows)<=MAX_SEGMENT,"learning schedule size")
    for row in rows:
        require(set(row)=={"episode","payload","learn","seed"},"learning schedule input schema")
        result.append({"episode":row["episode"],"payload_sha256":_hash(row["payload"]),
                       "learn":row["learn"],"seed":row["seed"]})
    _schedule(result)
    return result


def _schedule(schedule):
    require(type(schedule) is list and 2<=len(schedule)<=MAX_SEGMENT,"learning schedule size")
    seen=set();held=False;practice=0
    for s in schedule:
        require(type(s) is dict and set(s)=={"episode","payload_sha256","learn","seed"}
                and type(s["learn"]) is bool and type(s["seed"]) is int and 0<=s["seed"]<2**63,
                "learning schedule schema")
        identifier(s["episode"]);_hex(s["payload_sha256"])
        require(s["episode"] not in seen and not (held and s["learn"]),"learning unique practice-before-held schedule")
        seen.add(s["episode"]);held=held or not s["learn"];practice+=int(s["learn"])
    require(held,"learning schedule requires frozen evaluation")
    return practice


def plan_learning(prior,*,expected_checkpoint_sha256,authority_sha256,verifier_sha256,oracle_id,schedule):
    """Read-only authorization template, rooted in actual exhausted continuation."""
    require(type(prior) is ContinuationApplication and prior.resources()["resident_bytes"]==0,
            "learning exact cold prior continuation")
    _idle(prior.live);_hex(expected_checkpoint_sha256);_hex(authority_sha256);_hex(verifier_sha256);identifier(oracle_id)
    practice=_schedule(schedule);b=prior._boundary
    require(prior.checkpoint()==expected_checkpoint_sha256 and
            b["new_episodes"]==prior._continuation["prior_boundary"]["new_episodes"]+prior._grant["max_new_episodes"]
            and b["new_episodes"]+len(schedule)<=MAX_TOTAL
            and oracle_id not in (prior._grant["oracle_id"],prior._continuation["prior_grant"]["oracle_id"]),
            "learning exact exhausted prior checkpoint and new oracle")
    require(b["head_bases_sha256"]==_head_pin(prior._bases),"learning exact original head bases")
    for s in schedule:
        require(prior.live.db.execute("SELECT 1 FROM social_episodes_v1 WHERE session=? AND episode=?",
                    (prior.session,s["episode"])).fetchone() is None,"learning schedule collides with history")
    return {"contract":CONTRACT,"session":prior.session,"transition_sha256":prior._event_pin,
            "population_sha256":prior._chain[-1][1],"prior_continuation_sha256":prior._continuation_pin,
            "prior_checkpoint_sha256":expected_checkpoint_sha256,"prior_boundary":b,
            "baseline_guard":baseline_guard(prior.live.db),"base_heads_sha256":_head_pin(prior._bases),
            "authority_sha256":authority_sha256,"verifier_sha256":verifier_sha256,"oracle_id":oracle_id,
            "schedule":schedule,"max_learning_episodes":practice,"max_new_episodes":len(schedule),
            "max_head_updates":practice*5,"mutable_owners":["learned"] if practice else [],
            "weight_budget_bytes":prior._cap,"episode_budget":prior._plan["episode_budget"],
            "authorize_learning":bool(practice),"authorize_material_changes":False}


def _checkpoint(e,pin,seq,previous,boundary,episode=None,receipt=None,updates=None):
    return {"contract":CHECKPOINT,"session":e["session"],"learning_sha256":pin,"sequence":seq,
            "previous_sha256":previous,"boundary":boundary,"episode":episode,"receipt_sha256":receipt,
            "updates_sha256":updates}


def _genesis(e,bases):
    return {"prior_boundary":e["prior_boundary"],"base_heads_sha256":e["base_heads_sha256"],
            "current_heads_sha256":_head_pin(bases),"new_episodes":0,"learning_episodes":0,"head_updates":0,
            "episode_suffix_sha256":_hash([]),"workspace_suffix_sha256":_hash([]),"head_suffix_sha256":_hash([])}


def commit_learning(live,prior,event,*,expected_learning_sha256):
    _idle(live);_files((live,prior.live,prior.original,prior.audit))
    actual=plan_learning(prior,expected_checkpoint_sha256=event["prior_checkpoint_sha256"],
            authority_sha256=event["authority_sha256"],verifier_sha256=event["verifier_sha256"],
            oracle_id=event["oracle_id"],schedule=event["schedule"])
    require(actual==event and _hash(actual)==expected_learning_sha256,"learning explicit event pin")
    require(baseline_guard(live.db)==event["baseline_guard"],"learning exact prior live store")
    session=prior.session;db=live.db;pin=expected_learning_sha256
    cp=_checkpoint(event,pin,0,event["prior_checkpoint_sha256"],_genesis(event,prior._bases));c=_hash(cp)
    db.execute("BEGIN IMMEDIATE")
    try:
        require(baseline_guard(db)==event["baseline_guard"],"learning stale baseline")
        db.execute("CREATE TABLE "+EVENT+"(session TEXT PRIMARY KEY,event TEXT NOT NULL,sha TEXT NOT NULL)")
        db.execute("CREATE TABLE "+STEPS+"(session TEXT NOT NULL,owner TEXT NOT NULL,peer TEXT NOT NULL,revision INTEGER NOT NULL,"
                   "episode TEXT NOT NULL,record TEXT NOT NULL,sha TEXT NOT NULL,PRIMARY KEY(session,owner,peer,revision))")
        db.execute("CREATE TABLE "+JOURNAL+"(session TEXT NOT NULL,sequence INTEGER NOT NULL,record TEXT NOT NULL,"
                   "sha TEXT NOT NULL,PRIMARY KEY(session,sequence))")
        db.execute("CREATE TABLE "+HEAD+"(session TEXT PRIMARY KEY,sequence INTEGER NOT NULL,sha TEXT NOT NULL)")
        db.execute("INSERT INTO "+EVENT+" VALUES(?,?,?)",(session,_raw(event),pin))
        db.execute("INSERT INTO "+JOURNAL+" VALUES(?,?,?,?)",(session,0,_raw(cp),c))
        db.execute("INSERT INTO "+HEAD+" VALUES(?,?,?)",(session,0,c));db.commit()
    except BaseException:db.rollback();raise
    return {"learning_sha256":pin,"checkpoint_sha256":c}


def _head_ids(heads):
    return _hash([[o,p,rev,sha] for (o,p),(_,rev,sha,_) in sorted(heads.items())])


def _step(e,pin,previous,episode,key,base,current,impulse,reward):
    """Actual FP32 SGD from an explicitly identified imported/prior base."""
    owner,peer=key;w,rev,sha,origin=current
    require(owner=="learned" and type(rev) is int and rev>=0 and len(w)==32
            and all(type(v) in (float,int) and math.isfinite(v) for v in w)
            and type(reward) in (float,int) and reward in (-1.,0.,1.)
            and len(impulse)==32 and all(v in (0.,1.) for v in impulse) and sum(impulse)==1.,
            "learning exact mutable owner, bounded canonical impulse and reward")
    require(origin in ("independent-audit","neutral",STEP),"learning distinct source ancestry")
    x=torch.tensor(impulse,dtype=torch.float32);old=torch.tensor(w,dtype=torch.float32)
    before=float(old@x);lr=.15 if not peer else .2
    new=old+lr*(reward-before)*x
    require(torch.isfinite(new).all(),"learning finite FP32 update")
    record={"contract":STEP,"session":e["session"],"learning_sha256":pin,
            "transition_sha256":e["transition_sha256"],"previous_checkpoint_sha256":previous,
            "episode":episode,"owner":owner,"peer":peer,"revision":rev+1,"previous_sha256":sha,
            "base_sha256":base[2],"base_origin":base[3],"base_weights_sha256":_hash(list(base[0])),
            "impulse_sha256":_hash(impulse),"reward":float(reward),"lr":lr,"before":before,
            "after":float(new@x),"weights":new.tolist()}
    digest=_hash(record)
    result={"owner":owner,"peer":peer,"revision":rev+1,"sha256":digest,"reward":float(reward),
            "before":before,"after":float(new@x)}
    return record,result,(tuple(new.tolist()),rev+1,digest,STEP)


def targets(rr,owners,oracle,*,limit=5,mutable=("learned",)):
    """Recompute causal rewards from actual full, solo, removal and pair evidence."""
    group=tuple(rr["members"]);serial=rr["serial_causal"]
    require(list(group)==sorted(set(group)) and set(group)<=set(owners)
            and [tuple(a["members"]) for a in serial["attempts"]]==list(subsets(group,limit=limit)),
            "learning complete actual interventions")
    results={};total=dict.fromkeys(METRICS,0)
    for a in serial["attempts"]:
        values=a["contributions"]
        require(set(values)==set(a["members"]) and all(len(v)==1 and v[0] in (-1.,0.,1.) for v in values.values()),
                "learning exact intervention contributions")
        candidate=[math.fsum(v[0] for v in values.values())];ok,u=oracle(tuple(candidate))
        require(type(ok) is bool and type(u) in (float,int) and math.isfinite(u) and -1<=u<=1
                and a["candidate"]==candidate and a["assessment"]=={"verified":bool(ok and candidate[0] in (-1.,1.)),"utility":float(u)},
                "learning independently verified intervention")
        for k in METRICS:total[k]+=a["usage"][k]
        results[tuple(a["members"])]=a
    require(total==serial["actual"] and all(total[k]<=serial["planned"][k]<=serial["budget"][k] for k in METRICS),
            "learning actual resource accounting")
    full=results[group];empty=results[()]["assessment"];solo={k:results[(k,)]["assessment"] for k in group}
    without={k:results[tuple(v for v in group if v!=k)]["assessment"] for k in group}
    marginal,reward,independent=credit(full["assessment"],without,empty,solo)
    pair=pair_credit(None,group,results,empty)
    activation=independent_activation(activation_targets(group,pair),independent,results)
    require(rr["candidate"]==full["candidate"] and rr["contributions"]==full["contributions"]
            and rr["verified"]==full["assessment"]["verified"] and rr["utility"]==full["assessment"]["utility"]
            and rr["released"]==(rr["candidate"] if rr["verified"] else None)
            and rr["marginal"]==marginal and rr["without"]==without
            and serial["participation_credit"]==reward and serial["independent_competence"]==independent
            and serial["partner_credit"]==pair and serial["activation_credit"]==activation
            and serial["solo"]==solo and serial["empty"]==empty,"learning recomputed causal credit")
    return [((o,""),activation[o]) for o in group if o in mutable]+[
            ((o,p),pair[o][p]) for o in group if o in mutable for p in group if p in pair.get(o,{})]


def _derive(e,pin,previous,rr,bases,heads,learn,oracle):
    require(rr["serial_causal"]["initial_heads_sha256"]==_head_ids(heads),"learning exact pre-episode heads")
    wanted=targets(rr,{o for o,_ in bases},oracle)
    if not learn:wanted=[]
    records=[];updates=[];current=dict(heads)
    for key,reward in wanted:
        row,update,new=_step(e,pin,previous,rr["episode"],key,bases[key],current[key],rr["impulse"],reward)
        records.append(row);updates.append(update);current[key]=new
    return records,updates,current


def _scan(app,*,pending=False):
    db=app.live.db;e=app._learning;pin=app._learning_pin;session=app.session
    row=db.execute("SELECT session,event,sha FROM "+EVENT).fetchall()
    require(row==[(session,_raw(e),pin)] and _hash(e)==pin,"learning exact pinned event")
    limits=_prefix_limits(app.prior.live.db)
    require(baseline_guard(app.prior.live.db)==e["baseline_guard"]==
            baseline_guard(db,prefix=limits),"learning complete immutable prior history")
    rows=db.execute("SELECT rowid,session,episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 "
                    "WHERE rowid>? ORDER BY rowid LIMIT ?",(limits[APPEND[0]],MAX_SEGMENT+1)).fetchall()
    require(len(rows)<=e["max_new_episodes"],"learning bounded actual episode suffix")
    works=db.execute("SELECT rowid,scope,sha FROM serial_workspace_receipts_v1 WHERE rowid>? ORDER BY rowid LIMIT ?",
                     (limits[APPEND[1]],MAX_SEGMENT*32+1)).fetchall()
    stored=db.execute("SELECT session,owner,peer,revision,episode,record,sha FROM "+STEPS+
                      " ORDER BY rowid LIMIT ?",(MAX_STEPS+1,)).fetchall()
    require(len(works)<=MAX_SEGMENT*32 and len(stored)<=e["max_head_updates"],"learning bounded workspace and head suffix")
    journal=db.execute("SELECT session,sequence,record,sha FROM "+JOURNAL+" ORDER BY sequence LIMIT ?",
                       (MAX_SEGMENT+2,)).fetchall()
    require(len(journal)==len(rows)+1-int(pending) and len(journal)>=1,"learning atomic journal cardinality")
    current=dict(app._bases);previous=e["prior_checkpoint_sha256"];bound=_genesis(e,current)
    cp=_checkpoint(e,pin,0,previous,bound)
    require(journal[0]==(session,0,_raw(cp),_hash(cp)),"learning genesis checkpoint")
    previous=_hash(cp);pins=[previous];ep_pins=[];step_pins=[];cursor=step_cursor=practice=0;seen=set()
    for i,(rid,sess,ep,spec_sha,raw,rrpin) in enumerate(rows):
        s=e["schedule"][i];rr=json.loads(raw);p=rr["payload"];z=encode(app._plan["migration"]["registry"],p)
        spec={"population":app._chain[-1][0],"impulse":z,"payload":p,"oracle":e["oracle_id"],
              "shots":0,"seed":s["seed"],"learn":s["learn"],"recall":True,"all_active":False,
              "member_budget":5,"invite_budget":128,"serial_budget":e["episode_budget"],
              "residency":app._plan["source_boundary"]["residency"]}
        require(sess==session==rr["session"] and ep==rr["episode"]==s["episode"] and _hash(p)==s["payload_sha256"]
                and _hash(rr)==rrpin and rr["spec_sha256"]==spec_sha==_hash(spec)
                and rr["population_sha256"]==e["population_sha256"] and rr["oracle_id"]==e["oracle_id"]
                and rr["impulse"]==z and rr["residency"]==spec["residency"] and not rr["shot_ids"]
                and not any(k in rr for k in ("selection_intervention","selection_exclusions","failure_exploration"))
                and rr["serial_causal"]["budget"]==e["episode_budget"],"learning exact scheduled native receipt")
        verify_history(db,rr,PERSISTENT_POLICY,population_spec=app._chain[-1][0])
        oracle=app._verifier(ep,p)
        require(callable(oracle),"learning independent verifier callback")
        records,updates,next_heads=_derive(e,pin,previous,rr,app._bases,current,s["learn"],oracle)
        require(rr["updates"]==updates,"learning exact actual SGD receipt")
        for row,update in zip(records,updates):
            want=(session,row["owner"],row["peer"],row["revision"],ep,_raw(row),update["sha256"])
            require(step_cursor<len(stored) and stored[step_cursor]==want,"learning exact persisted update ancestry")
            step_cursor+=1;step_pins.append(update["sha256"])
        for a in rr["serial_causal"]["attempts"]:
            scope=a["scope"]
            require(scope not in seen and cursor<len(works) and works[cursor][1:]==(scope,a["workspace_sha256"]),
                    "learning exact ordered workspace suffix")
            seen.add(scope);cursor+=1
        current=next_heads;practice+=int(s["learn"]);ep_pins.append([rid,ep,rrpin])
        bound={"prior_boundary":e["prior_boundary"],"base_heads_sha256":e["base_heads_sha256"],
               "current_heads_sha256":_head_pin(current),"new_episodes":i+1,"learning_episodes":practice,
               "head_updates":step_cursor,"episode_suffix_sha256":_hash(ep_pins),
               "workspace_suffix_sha256":_hash(works[:cursor]),"head_suffix_sha256":_hash(step_pins)}
        cp=_checkpoint(e,pin,i+1,previous,bound,ep,rrpin,_hash(updates));digest=_hash(cp)
        if i+1<len(journal):
            require(journal[i+1]==(session,i+1,_raw(cp),digest),"learning checkpoint ancestry")
            previous=digest;pins.append(digest)
        else:
            require(pending and i==len(rows)-1,"learning uncommitted checkpoint")
    require(cursor==len(works) and step_cursor==len(stored),"learning orphan workspace or head update")
    require(db.execute("SELECT session,sequence,sha FROM "+HEAD).fetchall()==[(session,len(journal)-1,pins[-1])],
            "learning checkpoint head integrity")
    return bound,current,pins,cp


class LearningApplication(PersistentSerialApplication):
    """Managed actual native learning with independently pinned prior state."""
    def __init__(self,live,prior,*,expected_learning_sha256,expected_checkpoint_sha256,
                 verifier_sha256,verifier,_recovery=None):
        _idle(live);_files((live,prior.live,prior.original,prior.audit))
        _hex(expected_learning_sha256)
        if _recovery is not _RECOVER:_hex(expected_checkpoint_sha256)
        row=live.db.execute("SELECT event,sha FROM "+EVENT+" WHERE session=? AND length(event)<=?",
                            (prior.session,MAX_PROOF)).fetchone()
        require(row is not None and row[1]==expected_learning_sha256,"learning stored event pin")
        e=json.loads(row[0]);require(_hash(e)==expected_learning_sha256 and callable(verifier)
                and e["verifier_sha256"]==verifier_sha256,"learning independent verifier pin")
        actual=plan_learning(prior,expected_checkpoint_sha256=e["prior_checkpoint_sha256"],
                authority_sha256=e["authority_sha256"],verifier_sha256=verifier_sha256,
                oracle_id=e["oracle_id"],schedule=e["schedule"])
        require(actual==e,"learning exact prior authorization readback")
        self.live=live;self.prior=prior;self.original=prior.original;self.audit=prior.audit;self.session=prior.session
        for name in ("_chain","_event","_event_pin","_plan","_root","_child_root","_cap","_required","_bases"):
            setattr(self,name,getattr(prior,name))
        self._learning=e;self._learning_pin=expected_learning_sha256;self._verifier=verifier
        self._pop,self._peers,self._child=None,[],None
        self._boundary,self._current,pins,_=_scan(self)
        require(_recovery is _RECOVER or pins[-1]==expected_checkpoint_sha256,"learning stale checkpoint")
        self._current_pin=pins[-1]

    def _read_boundary(self):return _scan(self)[0]

    def prepare(self):
        result=super().prepare()
        self._pop._learning_heads=dict(self._current)
        return result

    def checkpoint(self):
        _idle(self.live);b,h,pins,_=_scan(self)
        require(b==self._boundary and h==self._current and pins[-1]==self._current_pin,"learning stale checkpoint")
        return self._current_pin

    def run(self,episode,payload,*,learn=False):
        _idle(self.live);self.checkpoint()
        require(self._pop is not None and self.resources()["resident_bytes"]==self._required,"learning explicit preparation required")
        n=self._boundary["new_episodes"];e=self._learning
        require(n<len(e["schedule"]),"learning exhausted schedule")
        s=e["schedule"][n];p=list(payload)
        require(episode==s["episode"] and _hash(p)==s["payload_sha256"] and learn is s["learn"],"learning exact scheduled episode")
        z=encode(self._pop._registry,p);oracle=self._verifier(episode,p)
        require(callable(oracle),"learning independent verifier callback")
        g={"marker":_MARKER,"running":True,"closed":False,"episode":episode,"oracle_id":e["oracle_id"],
           "budget":e["episode_budget"],"learning":self,"learn":learn,"previous_checkpoint":self._current_pin,"staged":[]}
        self._pop._runtime=g
        try:
            rr=self._pop.run(self.session,episode,z,p,oracle,oracle_id=e["oracle_id"],seed=s["seed"],
                             learn=learn,recall=True,member_budget=5,serial_budget=e["episode_budget"])
        finally:g["running"]=False;g["closed"]=True
        b,h,pins,_=_scan(self)
        require(pins[-1]==g["committed_checkpoint"] and b["new_episodes"]==n+1,"learning atomic actual commit")
        self._boundary,self._current,self._current_pin=b,h,pins[-1]
        self._pop._learning_heads=dict(h)
        return {"receipt":{k:v for k,v in rr.items() if k!="historical"},"receipt_sha256":_hash({k:v for k,v in rr.items() if k!="historical"}),
                "checkpoint_sha256":pins[-1]}

    def replay(self,episode):
        self.checkpoint()
        old=self.prior.live.db.execute("SELECT 1 FROM social_episodes_v1 WHERE session=? AND episode=?",(self.session,episode)).fetchone()
        if old is not None:return self.prior.replay(episode)
        row=self.live.db.execute("SELECT receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",(self.session,episode)).fetchone()
        require(row is not None,"learning replay missing")
        rr=json.loads(row[0]);require(_hash(rr)==row[1],"learning replay receipt integrity")
        return {"receipt":rr,"receipt_sha256":row[1],"historical":True}

    @classmethod
    def restore(cls,live,prior,**opts):return cls(live,prior,**opts)


def require_learning(pop,session,episode,learn):
    g=pop._runtime;app=g["learning"]
    require(type(app) is LearningApplication and type(pop) is PersistentPopulation and app._pop is pop
            and g["marker"] is _MARKER and g["running"] and not g["closed"] and session==app.session
            and episode==g["episode"] and learn is g["learn"]
            and (not learn or app._learning["authorize_learning"] is True)
            and app._current_pin==g["previous_checkpoint"],"learning exact managed authority")


def learning_locked_owners(pop):
    require(pop._runtime is not None and pop._runtime.get("learning") is not None,
            "persistent runtime frozen heads")
    require_learning(pop,pop._session,pop._runtime["episode"],True)
    return frozenset(set(pop.cores)-{"learned"})


def stage_update(pop,session,episode,owner,peer,x,reward,lr):
    require_learning(pop,session,episode,True);g=pop._runtime;app=g["learning"];key=(owner,peer)
    require(pop.db.in_transaction and owner=="learned" and key in app._bases
            and lr==(.15 if not peer else .2) and all((r["owner"],r["peer"])!=key for r in g["staged"]),
            "learning only actual unique newcomer update")
    record,update,_=_step(app._learning,app._learning_pin,app._current_pin,episode,key,
                         app._bases[key],app._current[key],x.tolist(),reward)
    g["staged"].append(record)
    return update


def before_commit(pop,receipt):
    g=pop._runtime;app=g["learning"];require_learning(pop,pop._session,receipt["episode"],g["learn"])
    require(pop.db.in_transaction,"learning atomic caller")
    db=pop.db
    for row in g["staged"]:
        db.execute("INSERT INTO "+STEPS+" VALUES(?,?,?,?,?,?,?)",(app.session,row["owner"],row["peer"],
                   row["revision"],row["episode"],_raw(row),_hash(row)))
    b,h,pins,cp=_scan(app,pending=True)
    require(pins[-1]==app._current_pin and b["new_episodes"]==app._boundary["new_episodes"]+1
            and cp["episode"]==receipt["episode"] and cp["receipt_sha256"]==_hash(receipt),"learning atomic checkpoint scope")
    digest=_hash(cp);n=b["new_episodes"]
    db.execute("INSERT INTO "+JOURNAL+" VALUES(?,?,?,?)",(app.session,n,_raw(cp),digest))
    changed=db.execute("UPDATE "+HEAD+" SET sequence=?,sha=? WHERE session=? AND sequence=? AND sha=?",
                       (n,digest,app.session,n-1,pins[-1]))
    require(changed.rowcount==1 and _scan(app)[2][-1]==digest,"learning atomic head CAS")
    g["committed_checkpoint"]=digest


def recover_one(live,prior,*,expected_previous_checkpoint_sha256,intended_episode,intended_payload_sha256,
                **opts):
    """Recover exactly one committed learning/held episode, never re-execute."""
    _hex(expected_previous_checkpoint_sha256);_hex(intended_payload_sha256);identifier(intended_episode)
    app=LearningApplication(live,prior,expected_checkpoint_sha256=None,_recovery=_RECOVER,**opts)
    _,_,pins,cp=_scan(app)
    require(len(pins)>=2 and pins[-2]==expected_previous_checkpoint_sha256 and cp["episode"]==intended_episode
            and app._learning["schedule"][cp["sequence"]-1]["payload_sha256"]==intended_payload_sha256,
            "learning recovery exact one intended episode")
    return {"checkpoint_sha256":pins[-1],"receipt_sha256":cp["receipt_sha256"],"episode":intended_episode,
            "head_updates":app._boundary["head_updates"],"native_allocations":0,"rerun":False}
