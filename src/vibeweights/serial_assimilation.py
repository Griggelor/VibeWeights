"""Separate bounded serial assimilation experiment, never a live revision.

The original managed four-owner population is immutable. A new experimental
session starts with zero social heads, same independent original materials,
and optionally one exact request-trained candidate or a control. All peers
use the ordinary local self/invitation heads and neutral exploration.
"""
from collections import Counter
from pathlib import Path
from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash,_hex
from .social_serial import ASSIMILATION_POLICY,SerialPeer,_cost,require,normalize_budget
from .social_serial_context import ContextGraphPeer,ContextWspPeer,native_payload,impulse
from .serial_variation_acquisition import AcquiredVariation,TAG
from .serial_requested_acquisition import CONTRACT as EXECUTION
from .serial_local_variation import _context
from .serial_reactivation_restore import _material_preflight
from .managed_serial_application import _idle,_construct,_release,_resident,_weight_cap,IMPULSE
from .native_material_registry import _root
from .graph_full_reproduction import architecture
from .reachability_weights import STEPS
from .reachability_protocol import decode

CONTRACT="serial-assimilation-experiment-v1"
ARMS=("none","clone-initial","clone-shuffled","clone-trained","mutation-initial","mutation-shuffled","mutation-trained")
MAX_PRACTICE=256
MAX_EPISODES=512
_MARKER=object()


class AcquiredReadoutPeer(SerialPeer):
    """Own frozen learned scalar output; no route or expected-answer input."""
    def __init__(self,id,child):
        self.id=identifier(id)
        require(type(child) is AcquiredVariation,"assimilation exact independent child")
        self.child=child;self.artifact_sha256=self.identity()

    def identity(self):
        return _hash(["serial-acquired-readout-peer-v1",self.id,self.child.sha])

    def ready(self):
        require(self.identity()==self.artifact_sha256,"assimilation child identity")
        self.child.assert_live()

    def cost(self,payload):
        native_payload(payload)
        if payload[0]!=TAG:return _cost()
        decode(payload[1:])
        shapes,_=architecture(self.child.m["architecture"])
        direct="clip.w" in shapes
        rec=156+2*144+156+2*shapes["sum.w"][0]+(12 if direct else 0)+12
        # Same conservative explicit FP32 recurrence bound as GraphNativeCore,
        # plus pooled readout. Not allocator peak or hashing temporaries.
        return _cost(native=1,buffers=4*(2*180+STEPS*rec+24+2*12+1+128))

    def request(self,ws,payload):return None
    def publish(self,ws,payload):return None
    def choose_consent(self,ws,offer,local_scores):return None

    def resolve(self,ws,request,payload):
        c=self.cost(payload)
        if not c["native_forwards"]:return 0.,0,0
        y=self.child.predict(list(payload))
        require(type(y) is int and y in (0,1),"assimilation learned output")
        return float(2*y-1),c["native_forwards"],c["buffer_bytes"]


def validate_population(pop):
    kinds=Counter(type(c) for c in pop.cores.values())
    original=Counter({ContextGraphPeer:1,ContextWspPeer:3})
    grown=original+Counter({AcquiredReadoutPeer:1})
    identity=IMPULSE
    if pop.impulse_source_sha256!=IMPULSE:
        from .serial_inherited_assimilation import InheritedPopulation
        from .serial_perception_runtime import validate_projection
        require(type(pop) is InheritedPopulation and pop._migration is not None,
            "assimilation migrated population requires verified projection")
        r=pop._fork_record
        validate_projection(r["snapshot"],r["snapshot_sha256"],r["migration"],r["migration_sha256"])
        identity=r["migration"]["new_impulse_sha256"]
    require(pop.width==32 and pop.output_width==1 and kinds in (original,grown)
        and pop.impulse_source_sha256==identity,"assimilation bounded experimental topology")
    peers=[p for p in pop.cores.values() if type(p) is ContextWspPeer]
    require(len({id(p.receiver) for p in peers})==len({id(p.bridge) for p in peers})==3,
        "assimilation independent original receivers")


def independent_activation(pair_targets,independent,results):
    """Actual solo competence complements real producer/recipient pair credit.

    No owner-type or context special case. An independently verified solo
    contribution is positive even when a larger coalition conflicts. A wrong
    nonzero solo output is negative absent a verified pair. Abstention alone
    is neutral. All feedback occurs after local participation is fixed.
    """
    out=dict(pair_targets)
    for k in out:
        if independent[k]:out[k]=1.
        elif out[k]!=1.:
            solo=results[(k,)]
            if not solo["assessment"]["verified"] and any(v!=0. for v in solo["candidate"]):
                out[k]=-1.
    return out


def _evidence(evaluation,execution,request,*,evaluation_sha256,execution_sha256,source_key,arm,checkpoint):
    _hex(evaluation_sha256);_hex(execution_sha256)
    require(_hash(evaluation)==evaluation_sha256 and _hash(execution)==execution_sha256
        and evaluation["contract"]=="serial-requested-acquisition-probe-v1" and evaluation["status"]=="COMPLETED"
        and evaluation["acquisition_pass"] is True and evaluation["admitted"] is False
        and evaluation["executions"][source_key]==execution_sha256 and evaluation["requests"][source_key]==request,
        "assimilation exact successful acquisition evidence")
    require(execution["contract"]==EXECUTION and not execution["admitted"]
        and execution["current_checkpoint"]==checkpoint==request["current_checkpoint"]
        and all(execution[k]==request[k] for k in ("bid_id","learning_plan_sha256","qualification_sha256","grant_sha256"))
        and execution["teacher_sha256"]==evaluation["teacher_sha256"]
        and execution["held_sha256"]==evaluation["held_sha256"],
        "assimilation request execution binding")
    require(arm in ARMS and set(execution["results"])==set(ARMS)-{"none"}
        and all(g is True for g in evaluation["gates"][source_key].values()),
        "assimilation qualified experiment arm")
    if arm=="none":return None
    child=execution["results"][arm];observed=evaluation["results"][source_key][arm]
    require(observed["weights_sha256"]==child["weights_sha256"]
        and observed["inherited_sha256"]==child["inherited_sha256"]
        and observed["old_correct"]==evaluation["held_cases"]==32
        and observed["abstains"] is True and child["bytes"]==99232,
        "assimilation actual child qualification")
    if arm.endswith("-trained"):require(observed["correct"]==32,"assimilation trained held competence")
    return child


def require_prepared(pop,session,oracle_id,budget,learn,shots,empty_shots,all_active,intervention,exclusions):
    grant=getattr(pop,"_assimilation_grant",None)
    require(grant is not None and grant["marker"] is _MARKER and not grant["closed"]
        and grant["running"] and grant["session"]==session and grant["oracle_id"]==oracle_id and grant["budget"]==budget
        and not all_active and intervention is None and exclusions is None,
        "assimilation prepared experiment and natural participation only")
    count=pop.db.execute("SELECT COUNT(*) FROM social_episodes_v1 WHERE session=?",(session,)).fetchone()[0]
    prior=grant["practice_calls"]
    require(count<MAX_EPISODES and (not learn or (not grant["frozen"] and prior<MAX_PRACTICE))
        and (learn or (not shots and not empty_shots)) and 0<=shots<=2 and 0<=empty_shots<=2,
        "assimilation bounded practice/frozen evaluation")


class AssimilationExperiment:
    def __init__(self,pop,grant,peers,child,report):
        self.pop=pop;self.grant=grant;self.peers=peers;self.child=child;self.report=report
        pop._assimilation_grant=grant

    def run(self,episode,payload,oracle,*,seed=0,practice=False,shots=0,empty_shots=0):
        require(not self.grant["closed"] and not self.grant["running"],"assimilation closed or busy handle")
        require(type(practice) is bool and (not practice or not self.grant["frozen"]),
            "assimilation frozen evaluation cannot resume practice")
        self.grant["running"]=True
        try:
            from .serial_perception_runtime import episode_impulse
            result=self.pop.run(self.grant["session"],episode,episode_impulse(self.pop,payload),payload,oracle,
                oracle_id=self.grant["oracle_id"],seed=seed,learn=practice,shots=shots,empty_shots=empty_shots,
                member_budget=5,recall=True,serial_budget=self.grant["budget"])
            if practice and not result["historical"]:self.grant["practice_calls"]+=1
            if not practice:self.grant["frozen"]=True
            return result
        finally:self.grant["running"]=False

    def release(self):
        if not self.grant["closed"]:
            require(not self.grant["running"],"assimilation busy release")
            self.grant["closed"]=True;_release(self.peers)
            if self.child is not None:self.child.t.clear()
        return {"resident_bytes":sum(_resident(p) for p in self.peers)+(
            sum(v.numel()*v.element_size() for v in self.child.t.values()) if self.child is not None else 0)}


def prepare_experiment(host,source,source_session,checkpoint,*,authorization_sha256,source_key,session,arm,
                       evaluation,execution,request,evaluation_sha256,execution_sha256,material_root,
                       child_root,weight_budget_bytes,episode_budget,oracle_id):
    """Explicit experimental preparation. No source edits or inherited head seeding."""
    from .social_learning import SocialPopulation
    from .social_revisions import history
    _idle(host);_idle(source);identifier(session);identifier(oracle_id)
    exists=host.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='social_population_v1'").fetchone()
    require(host is not source and host.db is not source.db and (not exists or not history(host.db,session)),
        "assimilation distinct fresh experiment session")
    a=host.db.execute("PRAGMA database_list").fetchone()[2];b=source.db.execute("PRAGMA database_list").fetchone()[2]
    require(not a or not b or Path(a).resolve()!=Path(b).resolve(),
        "assimilation distinct evidence store")
    child_info=_evidence(evaluation,execution,request,evaluation_sha256=evaluation_sha256,
        execution_sha256=execution_sha256,source_key=source_key,arm=arm,checkpoint=checkpoint)
    _,_,boundary,materials=_context(source,source_session,checkpoint,authorization_sha256)
    full=sum(r["bytes"] for r in materials);total=full+(child_info["bytes"] if child_info else 0)
    require(total<=_weight_cap(weight_budget_bytes),"assimilation full weight cap")
    budget=normalize_budget(episode_budget);root=_root(material_root)
    _material_preflight(root,materials,full)
    require((child_root is None)==(child_info is None),"assimilation exact experimental arm material")
    peers=[];child=None
    try:
        # Validate learned material before constructing the original native population.
        if child_info is not None:
            child=AcquiredVariation(child_root,expected_sha256=child_info["sha256"],
                weight_budget_bytes=child_info["bytes"])
            source_mode,mode=arm.split("-")
            require(child.m["source_mode"]==source_mode and child.m["mode"]==mode
                and child.m["teacher_sha256"]==execution["teacher_sha256"]
                and child.m["plan_sha256"]==execution["variation_plan_sha256"]
                and child.m["weights_sha256"]==child_info["weights_sha256"],
                "assimilation actual execution material")
        peers=_construct(root,materials,full,receiver_count=3)
        require(sum(_resident(p) for p in peers)==full,"assimilation original native residency")
        cores=list(peers)
        if child is not None:
            require("learned" not in {p.id for p in peers},"assimilation independent new owner identity")
            cores.append(AcquiredReadoutPeer("learned",child))
        pop=SocialPopulation(host,cores,width=32,credit_policy=ASSIMILATION_POLICY,impulse_source_sha256=IMPULSE)
        require(_context(source,source_session,checkpoint,authorization_sha256)[2]==boundary,
            "assimilation original source changed")
        report={"contract":CONTRACT,"source_checkpoint":checkpoint,"source_key":source_key,"arm":arm,
            "evaluation_sha256":evaluation_sha256,"execution_sha256":execution_sha256,
            "bid_id":execution["bid_id"],"population":pop.spec,"owned_weight_bytes":total,"admitted":False}
        grant={"marker":_MARKER,"session":session,"oracle_id":oracle_id,"budget":budget,"closed":False,"practice_calls":0,"running":False,"frozen":False}
        return AssimilationExperiment(pop,grant,peers,child,report)
    except BaseException:
        _release(peers)
        if child is not None:child.t.clear()
        raise
