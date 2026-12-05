"""Proof-bound single serial archive and frozen native continuation.

Only the already prepared four-owner reference is supported. Preserve all
identities/material on disk; commit one logical archive, then release the
chosen receiver's actual tensors. No implicit reconstruction or reactivation.
Cold restart from this checkpoint is a distinct future step.
"""
import json

from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash,_hex
from .managed_serial_application import (_idle,_get,_put,_episode,_size,_resident,_release,
    _weight_cap,capture_material,MAX_EPISODES)
from .managed_expanded_serial import _boundary,_event
from .managed_serial_retention import _signature
from .social_learning import SocialPopulation
from .social_revisions import history,historical
from .social_selection import _schema,residency_snapshot,CONTRACT as SELECTION,ACTIVE,ARCHIVED
from .social_serial import FOUR_POLICY,normalize_budget
from .social_serial_context import ContextWspPeer,ArchivedContextWspPeer,impulse
from .serial_selection_evidence import ELIGIBLE
from .serial_selection_readback import read_serial_selection_evidence

CONTRACT="serial-archive-authorization-v1"
CHECKPOINT="serial-archived-checkpoint-v1"


def require(ok,why):
    if not ok:raise ContractError(why)


def validate_archive_event(db,session,event,report,states):
    """Called by the existing journal reader, not by the generic selector."""
    require(not states and event["revision"]==1 and event["prior"]=="" and
        event["old"]==ACTIVE and event["target"]==ARCHIVED and report["contract"]==CONTRACT and
        report["session"]==session and report["old"]==ACTIVE and report["proposed"]==ARCHIVED and
        report["artifact_sha256"]==event["artifact_sha256"],
        "serial archive single explicit transition")
    for k in ("evidence_sha256","dataset_sha256","records_sha256","verifier_sha256","material_sha256"):_hex(report[k])
    identifier(report["oracle_id"]);normalize_budget(report["episode_budget"])
    raw,pin=db.execute("SELECT event,sha FROM social_serial_expansion_v1 WHERE session=?",(session,)).fetchone()
    expansion=json.loads(raw)
    require(_hash(expansion)==pin==report["source"]["expansion_sha256"] and expansion["current"]==event["population_sha256"],
        "serial archive expansion source")
    row=db.execute("SELECT record FROM managed_serial_records_v1 WHERE session=? AND sha=?",(session,expansion["proof"])).fetchone()
    require(row is not None,"serial archive missing expansion proof")
    proof=json.loads(row[0]);materials=proof["materials"]
    require(_hash(proof)==expansion["proof"] and _hash(materials)==report["material_sha256"],
        "serial archive material proof")
    owner=event["owner"];chosen=next((x for x in materials if x["id"]==owner),None)
    require(chosen is not None and chosen["kind"]=="receiver" and chosen["artifact_sha256"]==event["artifact_sha256"],
        "serial archive receiver identity")
    before=sum(x["bytes"] for x in materials);after=before-chosen["bytes"];d=report["owner_decision"]
    require(d["recommendation"]==ELIGIBLE and d["owned_bytes"]==chosen["bytes"] and
        d["distinct_verified_learning_inputs"]>=8 and d["forwards_saved"]>0 and d["steps_saved"]>0 and
        d["families"] and all(s["losses"]==s["baseline_failures"]==0 and s["cases"]>=4 for s in d["families"].values()),
        "serial archive actual eligibility")
    require(report["before_bytes"]==before and report["projected_required_bytes"]==after and
        after<=_weight_cap(report["weight_budget_bytes"])<=expansion["weight_budget_bytes"],
        "serial archive projected cap")


def require_archive_prepared(pop,state):
    require(pop.credit_policy==FOUR_POLICY and state["revision"]==1 and not state["important"] and
        len(state["archived"])==1 and state["archived"][0] in pop.cores,"serial archive residency policy")
    owner=state["archived"][0]
    require(type(pop.cores[owner]) in (ContextWspPeer,ArchivedContextWspPeer) and
        all(type(p) is not ArchivedContextWspPeer or k==owner for k,p in pop.cores.items()) and
        all(_resident(p)==(0 if k==owner else _size(p)) for k,p in pop.cores.items()),
        "serial archive explicit retained preparation")


def _archive_boundary(db,session,chain,expansion,report,state):
    b=_boundary(db,session,chain,expansion,expected_residency=state);source=report["source"]
    rows=db.execute("SELECT episode,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid",(session,)).fetchall()
    n=source["episodes"]
    require(type(n) is int and n<=len(rows) and _hash([[ep,sha] for ep,_,sha in rows[:n]])==source["episode_chain_sha256"]
        and b["head_revisions"]==source["head_revisions"] and b["head_chain_sha256"]==source["head_chain_sha256"],
        "serial archive frozen pre-archive prefix")
    for _,raw,_ in rows[n:]:
        rr=json.loads(raw)
        require(rr.get("residency")==state and rr["oracle_id"]==report["oracle_id"] and
            not rr["updates"] and not rr["shot_ids"] and not rr.get("selection_exclusions") and
            not rr.get("selection_intervention") and report["owner"] not in rr["members"],
            "serial archive productive receipt binding")
    return {**b,"residency":state}


class ArchivedSerialApplication:
    """Exclusive already-prepared handle, created only by authorize_archive."""
    def __init__(self,pop,session,chain,expansion,report,state):
        self.pop=pop;self.cooperation=pop._cooperation;self.session=session
        self.chain=chain;self.expansion=expansion;self.report=report;self.state=state
        self.owner=report["owner"];self.budget=normalize_budget(report["episode_budget"]);self.closed=False
        require_archive_prepared(pop,state)
        self._boundary=_archive_boundary(pop.db,session,chain,expansion,report,state)

    def resources(self):
        actual={k:_resident(p) for k,p in self.pop.cores.items()}
        return {"device":"cpu","before_bytes":self.report["before_bytes"],"required_bytes":self.report["projected_required_bytes"],
            "resident_bytes":sum(actual.values()),"owners":actual,"archived":list(self.state["archived"]),
            "scope":"owned CPU weights/indices/bridges, not allocator or physical peak"}

    def _prepared(self):
        require(not self.closed and history(self.pop.db,self.session)==self.chain and
            residency_snapshot(self.pop.db,self.session,self.chain)==self.state,"serial archive stale/closed handle")
        require_archive_prepared(self.pop,self.state)
        require(self.resources()["resident_bytes"]==self.report["projected_required_bytes"]<=self.report["weight_budget_bytes"],
            "serial archive retained cap")

    def run(self,episode,payload,oracle,*,seed=0):
        _idle(self.cooperation);identifier(episode);self._prepared();require(callable(oracle),"serial archive verifier")
        db=self.pop.db
        require(db.execute("SELECT 1 FROM social_episodes_v1 WHERE session=? AND episode=?",(self.session,episode)).fetchone() is None,
            "serial archive fresh episode required; use replay")
        require(db.execute("SELECT COUNT(*) FROM social_episodes_v1 WHERE session=?",(self.session,)).fetchone()[0]<MAX_EPISODES,
            "serial archive episode bound")
        p=list(payload)
        rr=self.pop.run(self.session,episode,impulse(p,"histogram"),p,oracle,oracle_id=self.report["oracle_id"],
            learn=False,recall=True,all_active=False,seed=seed,serial_budget=self.budget)
        r,sha=_episode(db,self.session,episode,self.chain[-1][0])
        require(r=={k:v for k,v in rr.items() if k!="historical"} and r.get("residency")==self.state and
            self.owner not in r["members"] and not r["updates"] and not r["shot_ids"],"serial archive actual release")
        self._prepared()
        return {"receipt":r,"receipt_sha256":sha}

    def replay(self,episode):
        _idle(self.cooperation);identifier(episode);self._prepared()
        raw=self.pop.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=? AND episode=?",
            (self.session,episode)).fetchone()
        require(raw is not None,"serial archive replay missing")
        spec,_=historical(self.chain,json.loads(raw[0]));r,sha=_episode(self.pop.db,self.session,episode,spec)
        return {"receipt":r,"receipt_sha256":sha,"historical":True}

    def checkpoint(self):
        _idle(self.cooperation);self._prepared()
        self._boundary=_archive_boundary(self.pop.db,self.session,self.chain,self.expansion,self.report,self.state)
        return _put(self.cooperation,self.session,{"contract":CHECKPOINT,"session":self.session,
            "authorization_sha256":_hash(self.report),"boundary":self._boundary,"state":self.state,
            "material_sha256":self.report["material_sha256"],"weight_budget_bytes":self.report["weight_budget_bytes"]})

    def release(self):
        _idle(self.cooperation)
        if not self.closed:
            try:self._boundary=_archive_boundary(self.pop.db,self.session,self.chain,self.expansion,self.report,self.state)
            finally:_release(self.pop.cores.values());self.closed=True
        return self.resources()


def authorize_archive(pop,session,audit,evidence_sha256,cases,*,dataset_sha256,evidence_oracle_id,owner,
                      material_root,weight_budget_bytes,oracle_id,verifier_sha256):
    """Read actual independent evidence, commit one event, release one owner.

    Full source must already be prepared within its admitted cap. Projected
    new cap is checked before event. If release fails after commit, no handle
    is returned and the raw runtime refuses the mismatched residency.
    """
    require(type(pop) is SocialPopulation and pop.credit_policy==FOUR_POLICY,"serial archive four-owner source")
    identifier(session);identifier(owner);identifier(oracle_id);_hex(verifier_sha256);_idle(pop._cooperation)
    chain=history(pop.db,session);expansion,event_pin=_event(pop.db,session,chain)
    require(chain[-1][0]==pop.spec and residency_snapshot(pop.db,session,chain) is None,"serial archive no prior transition")
    proof=_get(pop._cooperation,session,expansion["proof"]);materials=proof["materials"]
    require(owner in pop.cores and type(pop.cores[owner]) is ContextWspPeer,"serial archive receiver only")
    sizes={r["id"]:r["bytes"] for r in materials};before=sum(sizes.values());after=before-sizes[owner]
    require({k:_resident(p) for k,p in pop.cores.items()}==sizes and before<=expansion["weight_budget_bytes"],
        "serial archive source preparation")
    require(after<=_weight_cap(weight_budget_bytes)<=expansion["weight_budget_bytes"],"serial archive projected cap")
    require(capture_material(material_root,pop.cores.values(),receiver_count=3)==materials,"serial archive exact material")
    evidence=read_serial_selection_evidence(pop._cooperation,audit,session,evidence_sha256,cases,
        dataset_sha256=dataset_sha256,oracle_id=evidence_oracle_id)
    decision=evidence["owners"][owner]
    require(decision["recommendation"]==ELIGIBLE,"serial archive owner not eligible")
    measured=_get(audit,session,evidence_sha256)
    report={"contract":CONTRACT,"session":session,"owner":owner,"old":ACTIVE,"proposed":ARCHIVED,
        "artifact_sha256":pop.identities[owner],"source":evidence["source"],"evidence_sha256":evidence_sha256,
        "dataset_sha256":dataset_sha256,"records_sha256":evidence["records_sha256"],"owner_decision":decision,
        "exclusive_archive_sets":evidence["exclusive_archive_sets"],"material_sha256":_hash(materials),
        "before_bytes":before,"projected_required_bytes":after,"weight_budget_bytes":weight_budget_bytes,
        "episode_budget":normalize_budget(measured["episode_budget"]),"oracle_id":oracle_id,"verifier_sha256":verifier_sha256}
    rid=_hash(report);db=pop.db
    event={"contract":SELECTION,"session":session,"revision":1,"prior":"","owner":owner,
        "artifact_sha256":pop.identities[owner],"population_sha256":chain[-1][1],"old":ACTIVE,"target":ARCHIVED,"report_id":rid}
    sha=_hash(event)
    db.execute("BEGIN IMMEDIATE")
    try:
        require(_boundary(db,session,chain,expansion)==evidence["source"],"serial archive stale source")
        _schema(db);validate_archive_event(db,session,event,report,{})
        db.execute("INSERT INTO social_selection_reports_v1 VALUES(?,?,?)",(rid,session,json.dumps(report,sort_keys=True)))
        db.execute("INSERT INTO social_selection_events_v1 VALUES(?,?,?,?,?)",(session,1,"",json.dumps(event,sort_keys=True),sha))
        db.execute("INSERT INTO social_selection_heads_v1 VALUES(?,?,?)",(session,1,sha))
        state=residency_snapshot(db,session,chain)
        require(state=={"revision":1,"sha256":sha,"archived":[owner],"important":[]},"serial archive resulting state")
        db.commit()
    except BaseException:db.rollback();raise
    _release([pop.cores[owner]])
    return ArchivedSerialApplication(pop,session,chain,expansion,report,state)
