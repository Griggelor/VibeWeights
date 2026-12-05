"""One explicitly authorized serial ARCHIVED -> ACTIVE transition.

Positive conditional utility is not permission. Revalidate actual independent
audit receipts and require an explicit host availability-reserve policy and
full resource cap. Reuse retained peers; allocate only the archived receiver.
No automatic activation, learning, further transition or implicit reload.
"""
import json

from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash,_hex
from .native_material_registry import _root,_path
from .managed_serial_application import (_idle,_get,_put,_episode,_size,_resident,_release,
    _weight_cap,capture_material,validate_material,MAX_EPISODES,MAX_RECORD,IMPULSE)
from .managed_expanded_serial import _boundary
from .social_learning import SocialPopulation
from .social_revisions import history,historical
from .social_selection import residency_snapshot,CONTRACT as SELECTION,ACTIVE,ARCHIVED
from .social_serial import FOUR_POLICY,normalize_budget
from .social_serial_context import ContextWspPeer,ContextGraphPeer,impulse
from .looped_wsp import LoopedParityCore
from .graph_wsp_stitch import Stitch
from .serial_archive import ArchivedSerialApplication,_archive_boundary,CONTRACT as ARCHIVE,CHECKPOINT as ARCHIVE_CP,require
from .serial_archive_restore import archived_descriptor
from .serial_reactivation_evidence import CONTRACT as UTILITY
from .serial_reactivation_readback import READBACK,read_reactivation_evidence

CONTRACT="serial-reactivation-authorization-v1"
CHECKPOINT="serial-reactivated-checkpoint-v1"
POLICY="serial-availability-reserve-policy-v1"
GATES={"family_coverage","archived_baseline_correct","normal_retention","restored_stress_retention","no_stress_regression","causal_gain"}


def _policy(policy,owner,partner,evidence):
    require(type(policy) is dict and set(policy)=={"contract","owner","unavailable_owner","reason",
        "max_additional_owned_bytes","max_normal_extra_forwards","max_normal_extra_steps","host_policy_sha256"}
        and policy["contract"]==POLICY and policy["reason"]=="reserve-for-partner-unavailability"
        and policy["owner"]==owner and policy["unavailable_owner"]==partner and owner!=partner,
        "serial reactivation explicit availability policy")
    _hex(policy["host_policy_sha256"])
    require(all(type(policy[k]) is int and 0<=policy[k]<=2**40 for k in
        ("max_additional_owned_bytes","max_normal_extra_forwards","max_normal_extra_steps")),
        "serial reactivation policy limits")
    t=evidence["total"];g=evidence["gates"];families=evidence["families"]
    require(evidence["conditional_resilience_pass"] is True and evidence["reactivation_authorized"] is False
        and set(g)==GATES and all(v is True for v in g.values())
        and t["recoveries"]==t["causal_recoveries"]>=8
        and sum(f["recoveries"]>=4 for f in families.values())>=2
        and all(t[k]==0 for k in ("baseline_failures","normal_losses","restored_stress_failures","stress_losses")),
        "serial reactivation positive independent utility required")
    require(0<evidence["additional_owned_bytes"]<=policy["max_additional_owned_bytes"]
        and t["normal_extra_forwards"]<=policy["max_normal_extra_forwards"]
        and t["normal_extra_steps"]<=policy["max_normal_extra_steps"],"serial reactivation explicit cost approval")


def _record(db,session,pin):
    _hex(pin)
    row=db.execute("SELECT record FROM managed_serial_records_v1 WHERE session=? AND sha=? AND length(record)<=?",
        (session,pin,MAX_RECORD)).fetchone()
    require(row is not None,"serial reactivation missing bound record")
    v=json.loads(row[0]);require(_hash(v)==pin,"serial reactivation record pin")
    return v


def _journal(db,session,revision):
    row=db.execute("SELECT event,sha FROM social_selection_events_v1 WHERE session=? AND revision=?",
        (session,revision)).fetchone()
    require(row is not None,"serial reactivation missing selection event")
    event=json.loads(row[0]);require(_hash(event)==row[1],"serial reactivation event pin")
    rr=db.execute("SELECT report FROM social_selection_reports_v1 WHERE id=? AND session=? AND length(report)<=?",
        (event["report_id"],session,MAX_RECORD)).fetchone()
    require(rr is not None,"serial reactivation missing selection report")
    report=json.loads(rr[0]);require(_hash(report)==event["report_id"],"serial reactivation report pin")
    return event,row[1],report


def validate_reactivation_event(db,session,event,report,states):
    """Pure journal validation, no recursion into residency_snapshot."""
    owner=event["owner"]
    require(states=={owner:ARCHIVED} and event["revision"]==2 and event["old"]==ARCHIVED and event["target"]==ACTIVE
        and report["contract"]==CONTRACT and report["session"]==session and report["owner"]==owner
        and report["old"]==ARCHIVED and report["proposed"]==ACTIVE and report["artifact_sha256"]==event["artifact_sha256"],
        "serial reactivation single reverse transition")
    first,first_pin,auth=_journal(db,session,1)
    state={"revision":1,"sha256":first_pin,"archived":[owner],"important":[]}
    require(first["owner"]==owner and first["target"]==ARCHIVED and auth["contract"]==ARCHIVE
        and event["prior"]==first_pin and report["archive_authorization_sha256"]==first["report_id"]
        and event["population_sha256"]==first["population_sha256"]
        and report["source"]["residency"]==state,"serial reactivation prior archive binding")
    cp=_record(db,session,report["archived_checkpoint_sha256"])
    require(cp["contract"]==ARCHIVE_CP and cp["session"]==session and cp["authorization_sha256"]==first["report_id"]
        and cp["boundary"]==report["source"] and cp["state"]==state
        and cp["material_sha256"]==auth["material_sha256"]==report["material_sha256"],
        "serial reactivation source checkpoint")
    evidence=report["readback"];utility=report["utility"]
    require(_hash(evidence)==report["readback_sha256"] and evidence["contract"]==READBACK
        and _hash(utility)==evidence["report_sha256"]==report["utility_sha256"] and utility["contract"]==UTILITY
        and evidence["checkpoint_sha256"]==report["archived_checkpoint_sha256"]==utility["checkpoint_sha256"]
        and evidence["source"]==report["source"]==utility["source"] and evidence["owner"]==owner
        and all(evidence[k]==utility[k] for k in ("owner","unavailable","dataset_sha256","records_sha256","source","families",
            "total","gates","conditional_resilience_pass","reactivation_authorized","actual","additional_owned_bytes"))
        and utility["archive_authorization_sha256"]==first["report_id"],
        "serial reactivation independent evidence pins")
    _policy(report["policy"],owner,evidence["unavailable"],evidence)
    require(_hash(report["policy"])==report["policy_sha256"],"serial reactivation policy pin")
    require(any(x["owners"]==sorted([owner,evidence["unavailable"]]) and x["constraint"]=="NOT_BOTH"
        for x in auth["exclusive_archive_sets"]),"serial reactivation measured dependency")
    raw,exp_pin=db.execute("SELECT event,sha FROM social_serial_expansion_v1 WHERE session=?",(session,)).fetchone()
    expansion=json.loads(raw);proof=_record(db,session,expansion["proof"]);materials=proof["materials"]
    require(_hash(expansion)==exp_pin==report["source"]["expansion_sha256"] and expansion["current"]==event["population_sha256"]
        and _hash(materials)==report["material_sha256"],"serial reactivation admitted material")
    sizes={r["id"]:r["bytes"] for r in materials};full=sum(sizes.values())
    require(full==report["required_bytes"]==utility["full_bytes"] and full-sizes[owner]==auth["projected_required_bytes"]
        ==report["before_bytes"]==utility["retained_bytes"] and sizes[owner]==evidence["additional_owned_bytes"]
        and full<=_weight_cap(report["weight_budget_bytes"])<=expansion["weight_budget_bytes"],
        "serial reactivation full cap")
    identifier(report["oracle_id"]);_hex(report["verifier_sha256"])
    require(report["verifier_sha256"]==auth["verifier_sha256"] and
        normalize_budget(report["episode_budget"])==normalize_budget(auth["episode_budget"]),
        "serial reactivation verifier/budget pin")


def require_reactivation_prepared(pop,session,state):
    require(pop.credit_policy==FOUR_POLICY and state["revision"]==2 and not state["archived"] and not state["important"],
        "serial reactivation final residency")
    event,pin,report=_journal(pop.db,session,2)
    require(pin==state["sha256"] and event["population_sha256"]==_hash(pop.spec)
        and all(type(p) in (ContextGraphPeer,ContextWspPeer) and _resident(p)==_size(p) for p in pop.cores.values())
        and sum(_resident(p) for p in pop.cores.values())==report["required_bytes"]<=report["weight_budget_bytes"],
        "serial reactivation explicit full preparation")
    return report


def _reactivated_boundary(db,session,chain,expansion,report,state):
    b=_boundary(db,session,chain,expansion,expected_residency=state)
    _,_,auth=_journal(db,session,1)
    source=auth["source"];archive_end=report["source"];oldstate=archive_end["residency"]
    rows=db.execute("SELECT episode,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid",(session,)).fetchall()
    n,m=source["episodes"],archive_end["episodes"]
    require(type(n) is type(m) is int and 0<n<=m<=len(rows)
        and _hash([[ep,sha] for ep,_,sha in rows[:n]])==source["episode_chain_sha256"]
        and _hash([[ep,sha] for ep,_,sha in rows[:m]])==archive_end["episode_chain_sha256"]
        and b["head_revisions"]==source["head_revisions"]==archive_end["head_revisions"]
        and b["head_chain_sha256"]==source["head_chain_sha256"]==archive_end["head_chain_sha256"],
        "serial reactivation frozen history prefixes")
    for i,(_,raw,_) in enumerate(rows[n:],n):
        rr=json.loads(raw);archived=i<m
        require(rr.get("residency")== (oldstate if archived else state)
            and rr["oracle_id"]==(auth["oracle_id"] if archived else report["oracle_id"])
            and not rr["updates"] and not rr["shot_ids"] and not rr.get("selection_exclusions") and not rr.get("selection_intervention")
            and (not archived or report["owner"] not in rr["members"]),
            "serial reactivation historical residency/receipt binding")
    return {**b,"residency":state}


def _construct_receiver(root,row):
    """Load exactly one receiver; retained owners are not reconstructed."""
    archived_descriptor(root,row);w=None;b=None
    try:
        w=LoopedParityCore(_path(root,row["root"]),device="cpu")
        require(w.provenance==row["receiver_provenance"] and w.required_weight_bytes+96==row["bytes"],
            "serial reactivation receiver material")
        b=Stitch(_path(root,row["bridge_root"]),expected_sha256=row["bridge_sha256"],receiver=w)
        p=ContextWspPeer(row["id"],w,b)
        require(p.artifact_sha256==row["artifact_sha256"] and _resident(p)==_size(p)==row["bytes"],
            "serial reactivation receiver identity")
        return p
    except BaseException:
        if b is not None:b.t.clear()
        if w is not None:w.release_weights()
        raise


class ReactivatedSerialApplication:
    """Exclusive full resident frozen-natural handle, not a general lifecycle."""
    def __init__(self,pop,session,chain,expansion,report,state):
        self.pop=pop;self.cooperation=pop._cooperation;self.session=session;self.chain=chain;self.expansion=expansion
        self.report=report;self.state=state;self.owner=report["owner"];self.budget=normalize_budget(report["episode_budget"])
        self.closed=False;self._prepared()
        self._boundary=_reactivated_boundary(pop.db,session,chain,expansion,report,state)

    def resources(self):
        actual={k:_resident(p) for k,p in self.pop.cores.items()}
        return {"device":"cpu","before_bytes":self.report["before_bytes"],"required_bytes":self.report["required_bytes"],
            "resident_bytes":sum(actual.values()),"owners":actual,"archived":[],
            "scope":"owned CPU weights/indices/bridges, not allocator or physical peak"}

    def _prepared(self):
        require(not self.closed and history(self.pop.db,self.session)==self.chain and
            residency_snapshot(self.pop.db,self.session,self.chain)==self.state,"serial reactivation stale/closed handle")
        require(require_reactivation_prepared(self.pop,self.session,self.state)==self.report,"serial reactivation authority changed")

    def run(self,episode,payload,oracle,*,seed=0):
        _idle(self.cooperation);identifier(episode);self._prepared();require(callable(oracle),"serial reactivation verifier")
        db=self.pop.db
        require(db.execute("SELECT 1 FROM social_episodes_v1 WHERE session=? AND episode=?",(self.session,episode)).fetchone() is None,
            "serial reactivation fresh episode required; use replay")
        require(db.execute("SELECT COUNT(*) FROM social_episodes_v1 WHERE session=?",(self.session,)).fetchone()[0]<MAX_EPISODES,
            "serial reactivation episode bound")
        p=list(payload)
        rr=self.pop.run(self.session,episode,impulse(p,"histogram"),p,oracle,oracle_id=self.report["oracle_id"],
            learn=False,recall=True,all_active=False,seed=seed,serial_budget=self.budget)
        r,sha=_episode(db,self.session,episode,self.chain[-1][0])
        require(r=={k:v for k,v in rr.items() if k!="historical"} and r.get("residency")==self.state
            and not r["updates"] and not r["shot_ids"],"serial reactivation actual natural receipt")
        self._prepared();return {"receipt":r,"receipt_sha256":sha}

    def replay(self,episode):
        _idle(self.cooperation);identifier(episode);self._prepared()
        raw=self.pop.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=? AND episode=?",(self.session,episode)).fetchone()
        require(raw is not None,"serial reactivation replay missing")
        spec,_=historical(self.chain,json.loads(raw[0]));r,sha=_episode(self.pop.db,self.session,episode,spec)
        return {"receipt":r,"receipt_sha256":sha,"historical":True}

    def checkpoint(self):
        _idle(self.cooperation);self._prepared()
        self._boundary=_reactivated_boundary(self.pop.db,self.session,self.chain,self.expansion,self.report,self.state)
        return _put(self.cooperation,self.session,{"contract":CHECKPOINT,"session":self.session,
            "authorization_sha256":_hash(self.report),"boundary":self._boundary,"state":self.state,
            "material_sha256":self.report["material_sha256"],"weight_budget_bytes":self.report["weight_budget_bytes"]})

    def release(self):
        _idle(self.cooperation)
        if not self.closed:
            try:self._boundary=_reactivated_boundary(self.pop.db,self.session,self.chain,self.expansion,self.report,self.state)
            finally:_release(self.pop.cores.values());self.closed=True
        return self.resources()


def authorize_reactivation(app,source,selection_audit,archive_audit,full_audit,utility_sha256,cases,*,
        checkpoint_sha256,dataset_sha256,selection_cases,evidence_oracle_id,utility_oracle_id,readback_sha256,
        material_root,weight_budget_bytes,availability_policy,policy_sha256,oracle_id,verifier_sha256):
    """Only the live archived handle and externally pinned positive proof may activate."""
    require(type(app) is ArchivedSerialApplication,"serial reactivation archived handle")
    _idle(app.cooperation);app._prepared();identifier(oracle_id);_hex(verifier_sha256);_hex(readback_sha256)
    require(verifier_sha256==app.report["verifier_sha256"],"serial reactivation verifier pin")
    session=app.session;db=app.pop.db;chain=app.chain;expansion=app.expansion;owner=app.owner
    cp=_get(app.cooperation,session,checkpoint_sha256);before=_archive_boundary(db,session,chain,expansion,app.report,app.state)
    require(cp["contract"]==ARCHIVE_CP and cp["boundary"]==before and cp["state"]==app.state,
        "serial reactivation stale checkpoint")
    proof=_get(app.cooperation,session,expansion["proof"]);materials=proof["materials"];root=_root(material_root)
    require(_hash(materials)==app.report["material_sha256"]==cp["material_sha256"],"serial reactivation material pin")
    full=validate_material(root,materials,receiver_count=3);chosen=next(r for r in materials if r["id"]==owner)
    retained=[r for r in materials if r["id"]!=owner];peers=[p for k,p in app.pop.cores.items() if k!=owner]
    require(full<=_weight_cap(weight_budget_bytes)<=expansion["weight_budget_bytes"],"serial reactivation full cap")
    require(capture_material(root,peers,receiver_count=2)==retained,"serial reactivation exact retained material")
    require(type(availability_policy) is dict and _hash(availability_policy)==policy_sha256,"serial reactivation policy pin")
    # Independent cold revalidation occurs before any additional weight construction.
    evidence=read_reactivation_evidence(app.cooperation,source,selection_audit,archive_audit,full_audit,session,utility_sha256,cases,
        checkpoint_sha256=checkpoint_sha256,dataset_sha256=dataset_sha256,selection_cases=selection_cases,
        evidence_oracle_id=evidence_oracle_id,oracle_id=utility_oracle_id,verifier_sha256=verifier_sha256)
    require(_hash(evidence)==readback_sha256,"serial reactivation pinned independent readback")
    _policy(availability_policy,owner,evidence["unavailable"],evidence)
    utility=_get(full_audit,session,utility_sha256)
    report={"contract":CONTRACT,"session":session,"owner":owner,"old":ARCHIVED,"proposed":ACTIVE,
        "artifact_sha256":app.pop.identities[owner],"source":before,"archive_authorization_sha256":_hash(app.report),
        "archived_checkpoint_sha256":checkpoint_sha256,"utility_sha256":utility_sha256,"utility":utility,
        "readback_sha256":readback_sha256,"readback":evidence,"policy":availability_policy,"policy_sha256":policy_sha256,
        "material_sha256":_hash(materials),"before_bytes":app.report["projected_required_bytes"],"required_bytes":full,
        "weight_budget_bytes":weight_budget_bytes,"oracle_id":oracle_id,"verifier_sha256":verifier_sha256,"episode_budget":app.budget}
    rid=_hash(report);require(len(json.dumps(report,sort_keys=True).encode())<=MAX_RECORD,"serial reactivation authority bound")
    event={"contract":SELECTION,"session":session,"revision":2,"prior":app.state["sha256"],"owner":owner,
        "artifact_sha256":app.pop.identities[owner],"population_sha256":chain[-1][1],"old":ARCHIVED,"target":ACTIVE,"report_id":rid}
    sha=_hash(event);candidate=None;committed=False
    try:
        candidate=_construct_receiver(root,chosen)
        pop=SocialPopulation(app.cooperation,[*peers,candidate],width=32,credit_policy=FOUR_POLICY,impulse_source_sha256=IMPULSE)
        require(pop.spec==chain[-1][0] and capture_material(root,pop.cores.values(),receiver_count=3)==materials
            and sum(_resident(p) for p in pop.cores.values())==full,"serial reactivation full identity")
        db.execute("BEGIN IMMEDIATE")
        try:
            require(_archive_boundary(db,session,chain,expansion,app.report,app.state)==before,"serial reactivation stale source")
            validate_reactivation_event(db,session,event,report,{owner:ARCHIVED})
            db.execute("INSERT INTO social_selection_reports_v1 VALUES(?,?,?)",(rid,session,json.dumps(report,sort_keys=True)))
            db.execute("INSERT INTO social_selection_events_v1 VALUES(?,?,?,?,?)",(session,2,event["prior"],json.dumps(event,sort_keys=True),sha))
            n=db.execute("UPDATE social_selection_heads_v1 SET revision=2,sha=? WHERE session=? AND revision=1 AND sha=?",
                (sha,session,event["prior"])).rowcount
            require(n==1,"serial reactivation selection head compare-and-swap")
            state=residency_snapshot(db,session,chain)
            require(state=={"revision":2,"sha256":sha,"archived":[],"important":[]},"serial reactivation resulting state")
            _reactivated_boundary(db,session,chain,expansion,report,state)
            db.commit();committed=True
        except BaseException:db.rollback();raise
        app.closed=True
        return ReactivatedSerialApplication(pop,session,chain,expansion,report,state)
    except BaseException:
        if candidate is not None:_release([candidate])
        if committed:
            app.closed=True;_release(peers)
        raise
