"""Managed four-owner continuation after an explicit proof-bound revision.

Cold restore requires BOTH the production journal and the original
independent qualification audit. The original managed checkpoint pins
the pre-expansion boundary, verifier identity and old execution options.
The bounded expanded application never changes the population topology,
authorizes selection, or silently reconstructs weights during run.
Exclusive trusted idle host; persistent owned CPU material only.
"""
import json
import math
from copy import deepcopy

from .abi import ContractError
from .coalition import Cooperation
from .environment import identifier
from .qwen3_fragments import _hash,_hex
from .native_material_registry import _root
from .social_learning import SocialPopulation
from .social_revisions import history,historical,serial_expansion_shape
from .social_selection import residency_snapshot
from .social_serial import FOUR_POLICY,normalize_budget
from .social_serial_context import impulse,native_payload
from .reachability_protocol import decode,structural_signature
from .managed_serial_application import (_idle,_get,_put,_weight_cap,_qualification_check,_cases,
    _episode,_construct,_release,_resident,capture_material,validate_material,_spec,
    IMPULSE,CHECKPOINT,MAX_EPISODES,MAX_HEAD_ROWS)
from .serial_expansion_qualification import _actual,CONTRACT as PROOF

CONTRACT="managed-expanded-serial-v1"
EXPANDED_CHECKPOINT="managed-expanded-serial-checkpoint-v1"


def require(ok,why):
    if not ok:raise ContractError(why)


def _event(db,session,chain):
    require(len(chain)==2 and serial_expansion_shape(chain[0][0],chain[1][0]),
        "expanded serial exact two-revision chain")
    raw,sha=db.execute("SELECT event,sha FROM social_serial_expansion_v1 WHERE session=?",(session,)).fetchone()
    e=json.loads(raw);require(_hash(e)==sha,"expanded serial event pin")
    return e,sha


def _boundary(db,session,chain,event,*,expected_residency=None):
    """Validate all bounded actual workspaces and head revisions.

    Reconstruct the old prefix by row order and by the episode each
    head revision belongs to. No native objects are needed.
    """
    require(history(db,session)==chain and residency_snapshot(db,session,chain)==expected_residency,
        "expanded serial population/no selection transitions")
    source=event["parent_source"];old,oldsha=chain[0];new,newsha=chain[1]
    eps=db.execute("SELECT episode FROM social_episodes_v1 WHERE session=? ORDER BY rowid LIMIT ?",
        (session,MAX_EPISODES+1)).fetchall()
    require(type(source["episodes"]) is int and 0<source["episodes"]<=len(eps)<=MAX_EPISODES,
        "expanded serial episode bound")
    episodes=[];updates={}
    for i,(ep,) in enumerate(eps):
        prior=i<source["episodes"];spec=old if prior else new
        rec,sha=_episode(db,session,ep,spec)
        require(historical(chain,rec)==(old,oldsha) if prior else historical(chain,rec)==(new,newsha),
            "expanded serial historical revision order")
        if not prior:require(rec.get("population_sha256")==newsha,"expanded serial new receipt revision")
        require(set(rec["members"])<=set(spec["cores"]),"expanded serial historical owner")
        episodes.append([ep,sha])
        for u in rec["updates"]:
            key=(u["owner"],u["peer"],u["revision"])
            require(key not in updates and u["owner"] in spec["cores"] and
                (not u["peer"] or u["peer"] in spec["cores"] and u["peer"]!=u["owner"]),
                "expanded serial historical head owner/update")
            updates[key]=(ep,u["sha256"],prior)
    require(_hash(episodes[:source["episodes"]])==source["episode_chain_sha256"],
        "expanded serial parent episode prefix")
    rows=db.execute("SELECT owner,peer,revision,episode,previous,weights,sha FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision LIMIT ?",
        (session,MAX_HEAD_ROWS+1)).fetchall()
    require(len(rows)<=MAX_HEAD_ROWS,"expanded serial head bound")
    heads=[];oldheads=[];latest={};later=set()
    for o,p,rev,ep,prior,raw,sha in rows:
        key=(o,p);oldrev,oldpin=latest.get(key,(0,""));v=json.loads(raw)
        u=updates.pop((o,p,rev),None)
        require(o in new["cores"] and (not p or p in new["cores"] and o!=p) and
            rev==oldrev+1 and prior==oldpin and type(v) is list and len(v)==new["width"] and
            all(type(x) in (float,int) and math.isfinite(x) for x in v) and
            _hash([session,o,p,rev,ep,prior,v])==sha and u is not None and u[:2]==(ep,sha),
            "expanded serial head ancestry/episode binding")
        entry=[o,p,rev,sha];heads.append(entry);latest[key]=(rev,sha)
        if u[2]:
            require(key not in later,"expanded serial historical head order");oldheads.append(entry)
        else:later.add(key)
    require(not updates and len(oldheads)==source["head_revisions"] and _hash(oldheads)==source["head_chain_sha256"],
        "expanded serial parent head prefix/unbound updates")
    return {"population_sha256":newsha,"expansion_sha256":_hash(event),"episodes":len(episodes),
        "episode_chain_sha256":_hash(episodes),"head_revisions":len(heads),"head_chain_sha256":_hash(heads)}


class ExpandedSerialApplication:
    """Exclusive bounded reference with explicit preparation/release."""
    def __init__(self,cooperation,session,*,audit,material_root,parent_checkpoint_sha256,
                 oracle,oracle_id,verifier_sha256,weight_budget_bytes):
        _idle(cooperation);_idle(audit);identifier(session);identifier(oracle_id)
        _hex(verifier_sha256);_hex(parent_checkpoint_sha256)
        require(type(cooperation) is Cooperation and type(audit) is Cooperation and audit is not cooperation
            and audit.db is not cooperation.db and callable(oracle),"expanded serial separate audit/host")
        live=cooperation.db.execute("PRAGMA database_list").fetchone()[2]
        other=audit.db.execute("PRAGMA database_list").fetchone()[2]
        require(not live or not other or live!=other,"expanded serial separate audit file")
        self.cooperation=cooperation;self.audit=audit;self.session=session;self.root=_root(material_root)
        self._parent_pin=parent_checkpoint_sha256;self._oracle=oracle;self.oracle_id=oracle_id;self._verifier=verifier_sha256
        self._cap=_weight_cap(weight_budget_bytes);self._pop=None
        self._chain=history(cooperation.db,session)
        self._event,self._event_pin=_event(cooperation.db,session,self._chain)
        self._spec=self._chain[-1][0]
        self._proof=_get(cooperation,session,self._event["proof"])
        self._materials=deepcopy(self._proof["materials"])
        self._required=validate_material(self.root,self._materials,receiver_count=3)
        require(self._required<=self._cap<=self._event["weight_budget_bytes"],
            "expanded serial projected weight cap")
        self._budget=normalize_budget(self._event["serial_budget"])
        self._parent=_get(cooperation,session,self._parent_pin)
        self._qualified_structures=self._validate_proofs()
        self._boundary=_boundary(cooperation.db,session,self._chain,self._event)

    def _validate_proofs(self):
        _idle(self.cooperation);_idle(self.audit)
        db=self.cooperation.db
        require(history(db,self.session)==self._chain and _event(db,self.session,self._chain)==(self._event,self._event_pin),
            "expanded serial stale revision")
        p=_get(self.cooperation,self.session,self._parent_pin)
        require(p==self._parent and p["contract"]==CHECKPOINT and p["session"]==self.session and
            p["oracle_id"]==self.oracle_id and p["verifier_sha256"]==self._verifier and
            p["population"]==self._chain[0][0] and p["boundary"]==self._event["parent_source"] and
            p["qualification_sha256"]==self._proof["parent_qualification"] and
            p["materials"]==[r for r in self._materials if r["id"]!=self._event["owner"]] and
            _spec(p["materials"])==p["population"],"expanded serial parent checkpoint pin")
        require(validate_material(self.root,p["materials"])<=_weight_cap(p["weight_budget_bytes"]) and
            type(p["empty_shots"]) is int and 0<=p["empty_shots"]<=2,"expanded serial parent checkpoint options")
        normalize_budget(p["serial_budget"])
        original=_qualification_check(self.cooperation,self.session,self.root,p["materials"],p["qualification_sha256"])
        rec=_get(self.cooperation,self.session,self._event["proof"])
        independent=_get(self.audit,self.session,self._event["proof"])
        require(rec==independent==self._proof and rec["contract"]==PROOF and rec["qualified"] is True and
            rec["prospective_spec"]==self._spec and rec["parent_source"]==p["boundary"] and
            {r["id"]:r["artifact_sha256"] for r in self._materials}==self._spec["cores"] and
            rec["serial_budget"]==self._budget and rec["candidate"]==self._event["owner"],
            "expanded serial independent proof pin")
        cohort=_cases([c["payload"] for c in rec["cohort"]])
        require(cohort==rec["cohort"] and _hash(cohort)==rec["dataset_sha256"],"expanded serial proof cohort")
        mapping,qualified,pins=_actual(self.audit,rec["qualification_session"],self._spec,cohort,
            original["receivers"],rec["candidate"])
        require(qualified and mapping==rec["receivers"] and pins==rec["receipt_pins"],"expanded serial actual qualification")
        oldset={c["structure"] for c in original["cohort"]};newset={c["structure"] for c in cohort}
        require(not oldset&newset,"expanded serial qualification overlap")
        # Recheck the prospective qualification is disjoint from all old
        # episodes, not just from the old qualification. No future episode
        # can use either qualification cohort.
        rows=db.execute("SELECT episode FROM social_episodes_v1 WHERE session=? ORDER BY rowid LIMIT ?",
            (self.session,MAX_EPISODES+1)).fetchall()
        require(len(rows)<=MAX_EPISODES,"expanded serial episode bound")
        for (ep,) in rows:
            raw=db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=? AND episode=?",(self.session,ep)).fetchone()[0]
            p0=native_payload(json.loads(raw)["payload"])
            if p0 is not None:require(structural_signature(*decode(p0)[:2]) not in oldset|newset,
                "expanded serial qualification/runtime overlap")
        return oldset|newset

    def resources(self):
        return {"device":"cpu","required_bytes":self._required,
            "resident_bytes":0 if self._pop is None else sum(_resident(p) for p in self._pop.cores.values()),
            "owners":{r["id"]:r["bytes"] for r in self._materials},
            "scope":"owned CPU persistent weights/indices/bridges, not physical memory"}

    def _refresh(self):
        self._validate_proofs()
        b=_boundary(self.cooperation.db,self.session,self._chain,self._event)
        require(self._boundary is None or self._boundary==b,"expanded serial stale checkpoint boundary")
        return b

    def prepare(self):
        b=self._refresh()
        require(validate_material(self.root,self._materials,receiver_count=3)==self._required<=self._cap,
            "expanded serial projected weight cap")
        if self._pop is None:
            peers=_construct(self.root,self._materials,self._cap,receiver_count=3)
            try:
                pop=SocialPopulation(self.cooperation,peers,width=32,credit_policy=FOUR_POLICY,impulse_source_sha256=IMPULSE)
                require(pop.spec==self._spec and capture_material(self.root,peers,receiver_count=3)==self._materials,
                    "expanded serial reconstructed population")
                self._pop=pop
            except BaseException:_release(peers);raise
        self._boundary=b
        require(self.resources()["resident_bytes"]==self._required,"expanded serial explicit preparation")
        return self.resources()

    def release(self):
        _idle(self.cooperation)
        if self._pop is not None:
            try:self._boundary=self._refresh()
            finally:
                _release(self._pop.cores.values());self._pop=None
        return self.resources()

    def run(self,episode,payload,*,learn=False,seed=0):
        _idle(self.cooperation);identifier(episode)
        require(self._pop is not None and self.resources()["resident_bytes"]==self._required,
            "expanded serial explicit preparation required")
        require(type(learn) is bool and type(payload) in (tuple,list) and 2<=len(payload)<=128,
            "expanded serial episode schema")
        db=self.cooperation.db
        require(history(db,self.session)==self._chain,"expanded serial stale revision")
        require(residency_snapshot(db,self.session,self._chain) is None,"expanded serial selection not supported")
        p=list(payload);raw=native_payload(p)
        if raw is not None:require(structural_signature(*decode(raw)[:2]) not in self._qualified_structures,
            "expanded serial qualification overlap")
        row=db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=? AND episode=?",(self.session,episode)).fetchone()
        old=False
        if row:
            spec,_=historical(self._chain,json.loads(row[0]));old=spec==self._chain[0][0]
            _episode(db,self.session,episode,spec)
        else:
            require(db.execute("SELECT COUNT(*) FROM social_episodes_v1 WHERE session=?",(self.session,)).fetchone()[0]<MAX_EPISODES,
                "expanded serial episode budget exhausted")
            if learn:require(db.execute("SELECT COUNT(*) FROM social_heads_v1 WHERE session=?",(self.session,)).fetchone()[0]+16<=MAX_HEAD_ROWS,
                "expanded serial head budget exhausted")
        budget=self._parent["serial_budget"] if old else self._budget
        rr=self._pop.run(self.session,episode,impulse(p,"histogram"),p,self._oracle,oracle_id=self.oracle_id,
            all_active=False,learn=learn,recall=True,empty_shots=self._parent["empty_shots"] if learn else 0,
            seed=seed,serial_budget=budget)
        rec,sha=_episode(db,self.session,episode,self._chain[0][0] if old else self._spec)
        require(rec=={k:v for k,v in rr.items() if k!="historical"},"expanded serial persisted release")
        if not rr["historical"]:self._boundary=None
        return {"contract":CONTRACT,"episode":episode,"verified":rec["verified"],
            "output":rec["released"] if rec["verified"] else None,"receipt_sha256":sha,"historical":rr["historical"]}

    def checkpoint(self):
        b=self._refresh();self._boundary=b
        return _put(self.cooperation,self.session,{"contract":EXPANDED_CHECKPOINT,"session":self.session,
            "oracle_id":self.oracle_id,"verifier_sha256":self._verifier,"parent_checkpoint":self._parent_pin,
            "expansion_sha256":self._event_pin,"proof_sha256":self._event["proof"],"weight_budget_bytes":self._cap,
            "boundary":b})

    @classmethod
    def restore(cls,cooperation,session,sha,*,audit,material_root,oracle,oracle_id,verifier_sha256):
        rec=_get(cooperation,session,sha)
        require(type(rec) is dict and set(rec)=={"contract","session","oracle_id","verifier_sha256","parent_checkpoint",
            "expansion_sha256","proof_sha256","weight_budget_bytes","boundary"} and rec["contract"]==EXPANDED_CHECKPOINT
            and rec["session"]==session and rec["oracle_id"]==oracle_id and rec["verifier_sha256"]==verifier_sha256,
            "expanded serial checkpoint identity/verifier")
        app=cls(cooperation,session,audit=audit,material_root=material_root,parent_checkpoint_sha256=rec["parent_checkpoint"],
            oracle=oracle,oracle_id=oracle_id,verifier_sha256=verifier_sha256,weight_budget_bytes=rec["weight_budget_bytes"])
        require(app._boundary==rec["boundary"] and app._event_pin==rec["expansion_sha256"] and
            app._event["proof"]==rec["proof_sha256"],"expanded serial stale checkpoint boundary")
        return app
