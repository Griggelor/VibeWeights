"""Bounded opt-in serial causal execution within the existing social transaction.

First reference slice: exactly one independent graph producer and one WSP
receiver, one numeric graph query, one final signed port. Local social heads
select participants; phase execution only transports requests and activations.
No task-to-owner dispatch, no general multi-hop, no registry/device integration.
All kernels are explicitly prepared, immutable, and stateless across forwards.
"""
import json
import math
from collections import Counter
from itertools import combinations

import torch

from .abi import ContractError
from .coalition import Op
from .environment import identifier
from .qwen3_fragments import _hash
from .graph_native_core import GraphNativeCore, WORKSPACE
from .graph_wsp_serial import SLOT
from .graph_wsp_stitch import Stitch
from .looped_wsp import LoopedParityCore
from .reachability_protocol import decode
from .reachability_weights import encode_input
from .native_buffer_budget import require_bytes
from .serial_workspace import SerialWorkspace, WorkspaceLimits, install_journal, persist, read_receipt

POLICY="serial-causal-v1"
MIXED_POLICY="serial-multiport-causal-v1"
CONSENT_POLICY="serial-consent-causal-v1"
CONTEXT_POLICY="serial-context-causal-v1"
FOUR_POLICY="serial-context-four-causal-v1"
ASSIMILATION_POLICY="serial-context-acquired-experiment-v1"
PERSISTENT_POLICY="serial-context-acquired-persistent-v1"
SIX_POLICY="serial-context-six-experiment-v1"
SIX_PERSISTENT_POLICY="serial-context-six-persistent-v1"
POLICIES=(POLICY,MIXED_POLICY,CONSENT_POLICY,CONTEXT_POLICY,FOUR_POLICY,ASSIMILATION_POLICY,PERSISTENT_POLICY,SIX_POLICY,SIX_PERSISTENT_POLICY)
BUDGET="serial-causal-logical-budget-v1"
METRICS=("subsets","owner_steps","native_forwards","buffer_bytes","activation_bytes","events","oracle_calls")
ZERO=dict.fromkeys(METRICS,0)


def require(ok,why):
    if not ok:raise ContractError(why)


def normalize_budget(budget):
    require(type(budget) is dict and set(budget)=={"contract",*METRICS} and budget["contract"]==BUDGET,
        "serial causal budget schema")
    require(all(type(budget[k]) is int and 0<=budget[k]<=2**40 for k in METRICS),"serial causal budget values")
    return dict(budget)


def subsets(members,*,limit=2):
    """Deduplicate actual membership interventions, not output vectors."""
    group=tuple(sorted(members))
    require(len(group)==len(set(group)) and limit in (2,3,4,5,6) and len(group)<=limit,"serial causal membership bound")
    if limit in (4,5,6):
        return tuple(g for size in range(len(group)+1) for g in combinations(group,size))
    return tuple(sorted({group,(),*((k,) for k in group),
        *(tuple(p for p in group if p!=k) for k in group)},key=lambda g:(len(g),g)))


def _cost(*,native=0,buffers=0,activation=0,events=0):
    return {"owner_steps":1,"native_forwards":native,"buffer_bytes":buffers,
        "activation_bytes":activation,"events":events}


class SerialPeer:
    output_width=1
    def contribute(self,payload):
        raise ContractError("serial peer requires causal execution policy")


class GraphStatePeer(SerialPeer):
    def __init__(self,id,core):
        self.id=identifier(id)
        require(type(core) is GraphNativeCore and core.kind in
            ("direct-recurrent-reachability-v1","trained-recurrent-local-gates-v1"),"serial graph peer core")
        self.core=core
        self.artifact_sha256=self.identity()

    def identity(self):
        return _hash(["social-graph-state-v1",self.id,self.core.artifact_sha256])

    def ready(self):
        require(self.identity()==self.artifact_sha256 and self.core._kernel is not None and
            self.core.resident_weight_bytes()==self.core.required_weight_bytes,"serial graph explicit preparation")
        self.core.assert_live()

    def cost(self,payload):
        n=decode(payload)[0]
        return _cost(native=1,buffers=self.core._workspace(1),activation=4*n,events=2)

    def request(self,ws,payload):
        return None

    def publish(self,ws,payload):
        n=decode(payload)[0]
        require_bytes(WORKSPACE,self.core._workspace(1),self.core._workspace(1))
        state=self.core._kernel.forward(encode_input(payload)[None,:],return_state=True)[0,:n]
        return ws.publish(self.id,port="p",space=SLOT,revision=1,width=n,validity="VALID",value=state)

    def consent(self,ws,offer):
        if offer is not None:
            choices=ws.compatible_requests(self.id,offer)
            if len(choices)==1:ws.grant(self.id,offer,choices[0])

    def resolve(self,ws,request,payload):
        return 0.,self.cost(payload)["native_forwards"],self.cost(payload)["buffer_bytes"]


class WspStatePeer(SerialPeer):
    def __init__(self,id,receiver,bridge):
        self.id=identifier(id)
        require(type(receiver) is LoopedParityCore and receiver.backend=="torch" and receiver.device.type=="cpu"
            and type(bridge) is Stitch and bridge.m["mode"]=="paired"
            and bridge.m["receiver"]==receiver.provenance["weights_sha256"],"serial WSP peer core")
        self.receiver=receiver;self.bridge=bridge;self.artifact_sha256=self.identity()

    def identity(self):
        return _hash(["social-wsp-state-v1",self.id,self.receiver.provenance,self.bridge.sha])

    def ready(self):
        require(self.identity()==self.artifact_sha256 and self.receiver.parameter_bytes()==self.receiver.required_weight_bytes,
            "serial WSP explicit preparation")
        self.receiver.assert_live();self.bridge.assert_live()

    def cost(self,payload):
        n=decode(payload)[0]
        return _cost(native=2,buffers=8*n*(1+6+6)+self.receiver.cache_payload_bytes(n+1,n),events=2)

    def request(self,ws,payload):
        return ws.request(self.id,port="p",space=SLOT,revision=1,width=decode(payload)[0])

    def publish(self,ws,payload):
        return None

    def consent(self,ws,offer):
        pass

    def resolve(self,ws,request,payload):
        offer=ws.granted_offer(self.id,request)
        if offer is None:return 0.,0,0
        n=decode(payload)[0]
        bridge_bytes=8*n*(1+6+6);cache_bytes=self.receiver.cache_payload_bytes(n+1,n)
        require_bytes("serial reference bridge",bridge_bytes,bridge_bytes)
        state=ws.consume(self.id,offer,request)
        out=self.receiver.forward_embeddings(self.bridge.forward(state),cache_budget_bytes=cache_bytes)
        require(out["id"] in (0,1) and out["tokens"]==n+1 and out["loops"]==n,"serial WSP result")
        return float(2*out["id"]-1),2,bridge_bytes+cache_bytes


def validate_population(pop):
    if pop.credit_policy==SIX_PERSISTENT_POLICY:
        from .serial_six_runtime import validate_population
        validate_population(pop)
        return
    if pop.credit_policy==SIX_POLICY:
        from .serial_six_experiment import validate_population
        validate_population(pop)
        return
    if pop.credit_policy==PERSISTENT_POLICY:
        from .serial_persistent_runtime import validate_population
        validate_population(pop)
        return
    if pop.credit_policy==ASSIMILATION_POLICY:
        from .serial_assimilation import validate_population
        validate_population(pop)
        return
    if pop.credit_policy in (CONTEXT_POLICY,FOUR_POLICY):
        from . import social_serial_context
        social_serial_context.validate_population(pop,receivers=3 if pop.credit_policy==FOUR_POLICY else 2)
        return
    if pop.credit_policy==CONSENT_POLICY:
        from . import social_serial_consent
        social_serial_consent.validate_population(pop)
        return
    if pop.credit_policy==MIXED_POLICY:
        from . import social_serial_mixed
        social_serial_mixed.validate_population(pop)
        return
    require(pop.output_width==1 and Counter(type(c) for c in pop.cores.values())==
        Counter({GraphStatePeer:1,WspStatePeer:1}),"serial causal reference population")


def plan(pop,payload,members):
    mixed=pop.credit_policy==MIXED_POLICY
    if mixed:
        from .social_serial_mixed import validate_payload
        validate_payload(payload)
    elif pop.credit_policy in (CONTEXT_POLICY,FOUR_POLICY,ASSIMILATION_POLICY,PERSISTENT_POLICY,SIX_POLICY,SIX_PERSISTENT_POLICY):
        from .social_serial_context import native_payload
        native_payload(payload)
    else:decode(payload)
    plans={}
    limit=6 if pop.credit_policy in (SIX_POLICY,SIX_PERSISTENT_POLICY) else 5 if pop.credit_policy in (ASSIMILATION_POLICY,PERSISTENT_POLICY) else 4 if pop.credit_policy==FOUR_POLICY else 3 if mixed or pop.credit_policy in (CONSENT_POLICY,CONTEXT_POLICY) else 2
    for group in subsets(members,limit=limit):
        cap={**ZERO,"subsets":1,"oracle_calls":1}
        for owner in group:
            for k,v in pop.cores[owner].cost(payload).items():cap[k]+=v
        plans[group]=cap
    aggregate={k:sum(v[k] for v in plans.values()) for k in METRICS}
    return plans,aggregate


def diagnostic_budget(pop,payload,members):
    """Explicit test cap, not an automatic production budget allocator."""
    return {"contract":BUDGET,**plan(pop,payload,members)[1]}


def credit(full,without,empty,solo):
    """Participation reward differs from independent solo competence.

    Positive requires a verified full result lost in a real removal
    intervention, plus utility improvement. Negative requires verified
    removal and failed full output, plus utility improvement on removal.
    No positive reward for co-occurrence or merely emitting a zero vector.
    """
    marginal={};participation={};independent={}
    for k,v in without.items():
        d=full["utility"]-v["utility"]
        marginal[k]=max(-1.,min(1.,d))
        participation[k]=1. if full["verified"] and not v["verified"] and d>0 else (
            -1. if not full["verified"] and v["verified"] and d<0 else 0.)
        independent[k]=bool(solo[k]["verified"] and not empty["verified"] and solo[k]["utility"]>empty["utility"])
    return marginal,participation,independent


def verify_history(db,receipt,policy=POLICY,*,population_spec=None):
    serial=receipt.get("serial_causal")
    require(type(serial) is dict and serial.get("contract")==policy,"serial history contract")
    if policy in (FOUR_POLICY,ASSIMILATION_POLICY,PERSISTENT_POLICY,SIX_POLICY,SIX_PERSISTENT_POLICY):
        require(type(population_spec) is dict and population_spec.get("credit_policy")==policy
            and set(receipt["members"])<=set(population_spec["cores"]),"serial four historical population")
        require([tuple(a["members"]) for a in serial["attempts"]]==list(subsets(receipt["members"],limit=6 if policy in (SIX_POLICY,SIX_PERSISTENT_POLICY) else 5 if policy in (ASSIMILATION_POLICY,PERSISTENT_POLICY) else 4)),
            "serial four complete interventions")
    for index,row in enumerate(serial["attempts"]):
        old=read_receipt(db,row["scope"],expected_sha256=row["workspace_sha256"])
        require(old["spec"]["eligible"]==row["members"] and old["spec"]["session"]==receipt["session"]
            and old["spec"]["episode"]==receipt["episode"],"serial historical workspace binding")
        if policy in (FOUR_POLICY,ASSIMILATION_POLICY,PERSISTENT_POLICY,SIX_POLICY,SIX_PERSISTENT_POLICY):
            spec=old["spec"]
            require(spec["population_sha256"]==_hash(population_spec) and spec["owners"]==population_spec["cores"]
                and spec["attempt"]==f"{index}-{_hash([receipt['spec_sha256'],serial['initial_heads_sha256'],tuple(row['members'])])}",
                "serial four historical workspace population/attempt binding")
        if policy in (CONSENT_POLICY,CONTEXT_POLICY,FOUR_POLICY,ASSIMILATION_POLICY,PERSISTENT_POLICY,SIX_POLICY,SIX_PERSISTENT_POLICY):
            from .social_serial_consent import verify_decisions
            require(old["spec"]["payload_sha256"]==_hash(receipt["payload"]),"consent historical payload")
            verify_decisions(row["consent"],old)
    if 'failure_exploration' in receipt:
        require(policy==CONTEXT_POLICY,'serial failure exploration context')
        from .social_failure_exploration import verify_requests
        verify_requests(db,receipt)


def execute(pop,session,episode,x,z,payload,oracle,oracle_id,spec_sha,eligible,members,initial,scores,events,
            shot_ids,exploration_members,learn,budget,residency,chain,selection_intervention,selection_exclusions,
            shot_recall,empty_shots,empty_trigger,attempted,*,failure_record=None):
    require(pop.db.in_transaction,"serial caller transaction")
    validate_population(pop)
    plans,aggregate=plan(pop,payload,members)
    require(all(aggregate[k]<=budget[k] for k in METRICS),"serial aggregate budget exceeded")
    for owner in sorted(members):pop.cores[owner].ready()
    # Heads stay frozen across the interventions; learning occurs once after all.
    head_pin=_hash([[a,b,*pop._head(session,a,b)[1:]] for a in sorted(eligible)
        for b in ["",*sorted(eligible-{a})]])
    mixed=pop.credit_policy==MIXED_POLICY
    context=pop.credit_policy in (CONTEXT_POLICY,FOUR_POLICY,ASSIMILATION_POLICY,PERSISTENT_POLICY,SIX_POLICY,SIX_PERSISTENT_POLICY)
    consent=pop.credit_policy in (CONSENT_POLICY,CONTEXT_POLICY,FOUR_POLICY,ASSIMILATION_POLICY,PERSISTENT_POLICY,SIX_POLICY,SIX_PERSISTENT_POLICY)
    if mixed:
        from .social_serial_mixed import limits
        workspace_limits=limits(payload)
    elif context:
        from .social_serial_context import limits
        workspace_limits=limits(payload,receivers=3 if pop.credit_policy in (FOUR_POLICY,ASSIMILATION_POLICY,PERSISTENT_POLICY,SIX_POLICY,SIX_PERSISTENT_POLICY) else 2)
    else:workspace_limits=WorkspaceLimits(offers=1,requests=2 if consent else 1,events=5 if consent else 4,width=decode(payload)[0],published_bytes=4*decode(payload)[0])
    attempts=[];results={};actual=dict(ZERO)
    for index,(group,cap) in enumerate(plans.items()):
        ws=SerialWorkspace(session=session,episode=episode,attempt=f"{index}-{_hash([spec_sha,head_pin,group])}",
            population_sha256=_hash(pop.spec),payload_sha256=_hash(list(payload)),
            owners=pop.identities,eligible=group,
            limits=workspace_limits)
        peers=[pop.cores[k] for k in group]
        requests={p.id:p.request(ws,payload) for p in peers}
        offers={p.id:p.publish(ws,payload) for p in peers}
        decisions=[]
        for p in peers:
            if consent:
                local={k:float(pop._head(session,p.id,k)[0]@x) for k in group if k!=p.id}
                decision=p.choose_consent(ws,offers[p.id],local)
                if decision is not None:decisions.append(decision)
            else:p.consent(ws,offers[p.id])
        contributions={};forwards=0;buffers=0
        for p in peers:
            val,n,b=p.resolve(ws,requests[p.id],payload)
            contributions[p.id]=list(val) if mixed else [val]
            require(len(contributions[p.id])==pop.output_width and all(v in (-1.,0.,1.) for v in contributions[p.id]),"serial signed contribution")
            forwards+=n;buffers+=b
        record=ws.finish()
        require(set(record["grants"])==set(record["consumed"]),"serial unconsumed grant")
        usage={"subsets":1,"owner_steps":len(peers),"native_forwards":forwards,"buffer_bytes":buffers,
            "activation_bytes":record["published_bytes"],"events":len(record["events"]),"oracle_calls":1}
        require(all(usage[k]<=cap[k] for k in METRICS),"serial actual budget mismatch")
        for k in METRICS:actual[k]+=usage[k]
        total=[math.fsum(v[i] for v in contributions.values()) for i in range(pop.output_width)]
        ok,u=oracle(tuple(total))
        require(type(ok) is bool and type(u) in (float,int) and math.isfinite(u) and -1<=u<=1,"serial oracle contract")
        # In this signed-output ABI zero means abstention, never a release.
        valid=all(v in (-1.,0.,1.) for v in total) and any(v!=0. for v in total)
        assessment={"verified":bool(ok and valid),"utility":float(u)}
        sha=persist(pop.db,ws)
        row={"members":list(group),"scope":ws.scope,"workspace_sha256":sha,"assessment":assessment,
            "candidate":total,"contributions":contributions,"usage":usage}
        if consent:row["consent"]=decisions
        results[group]=row;attempts.append(row)
    require(all(actual[k]<=aggregate[k] for k in METRICS),"serial aggregate actual mismatch")
    group=tuple(sorted(members));full=results[group];empty=results[()]["assessment"]
    solo={k:results[(k,)]["assessment"] for k in group}
    without={k:results[tuple(v for v in group if v!=k)]["assessment"] for k in group}
    marginal,reward,independent=credit(full["assessment"],without,empty,solo)
    partner_credit={}
    if consent:
        from .social_serial_consent import pair_credit
        partner_credit=pair_credit(pop,group,results,empty)
    activation_credit=reward
    if context:
        from .social_serial_context import activation_targets
        activation_credit=activation_targets(group,partner_credit)
    if pop.credit_policy in (ASSIMILATION_POLICY,PERSISTENT_POLICY,SIX_POLICY,SIX_PERSISTENT_POLICY):
        from .serial_assimilation import independent_activation
        activation_credit=independent_activation(activation_credit,independent,results)
    changes=[]
    if learn:
        if pop.credit_policy==SIX_PERSISTENT_POLICY:
            from .serial_six_plasticity import locked_owners
            persistent_locked=locked_owners(pop)
        else:persistent_locked=frozenset()
        locked=persistent_locked
        if pop.credit_policy==SIX_POLICY:
            from .serial_six_experiment import locked_owners
            locked=locked_owners(pop)
        if pop.credit_policy==PERSISTENT_POLICY:
            from .serial_persistent_learning import learning_locked_owners
            locked=learning_locked_owners(pop)
        if pop.credit_policy==ASSIMILATION_POLICY:
            from .serial_inherited_assimilation import InheritedPopulation
            if type(pop) is InheritedPopulation:
                locked=pop.inherited_owners
        for k in group:
            if k not in locked:changes.append(pop._update(session,episode,k,"",x,activation_credit[k],.15))
        for owner in group:
            if owner in locked:continue
            for peer in group:
                if owner==peer:continue
                if consent:
                    if peer in partner_credit.get(owner,{}):
                        changes.append(pop._update(session,episode,owner,peer,x,partner_credit[owner][peer],.2))
                elif mixed:
                    # Neutral observations must also update local invitation
                    # heads, unlike the scalar first reference.
                    target=1. if reward[owner]>0 and reward[peer]>0 else (-1. if reward[peer]<0 else 0.)
                    changes.append(pop._update(session,episode,owner,peer,x,target,.2))
                elif reward[owner]>0 and reward[peer]>0:
                    changes.append(pop._update(session,episode,owner,peer,x,1.,.2))
                elif reward[peer]<0 and not shot_ids:
                    changes.append(pop._update(session,episode,owner,peer,x,-1.,.2))
    events.extend({"kind":(Op.PROBE if k in exploration_members else Op.PROPOSE).name,"owner":k,"peer":None} for k in group)
    verified=full["assessment"]["verified"]
    receipt={"contract":"social-episodes-v1","session":session,"episode":episode,"spec_sha256":spec_sha,
        "oracle_id":oracle_id,"impulse":list(z),"payload":list(payload),"scores":scores,"self_activated":initial,
        "shot_ids":shot_ids,"members":list(group),"events":events,"contributions":full["contributions"],
        "candidate":full["candidate"],"verified":verified,"released":full["candidate"] if verified else None,
        "utility":full["assessment"]["utility"],"without":without,"marginal":marginal,"updates":changes,
        "core_calls":actual["owner_steps"],"oracle_calls":actual["oracle_calls"],
        "serial_causal":{"contract":pop.credit_policy,"initial_heads_sha256":head_pin,"attempts":attempts,
            "budget":budget,"planned":aggregate,"actual":actual,"participation_credit":reward,
            "independent_competence":independent,"solo":solo,"empty":empty}}
    if consent:receipt["serial_causal"]["partner_credit"]=partner_credit
    if context:receipt["serial_causal"]["activation_credit"]=activation_credit
    if failure_record is not None:receipt['failure_exploration']=failure_record
    if residency is not None:receipt["residency"]=residency
    if len(chain)>1:receipt["population_sha256"]=chain[-1][1]
    if selection_intervention is not None:receipt["selection_intervention"]=list(selection_intervention)
    if selection_exclusions is not None:receipt["selection_exclusions"]=list(selection_exclusions)
    if empty_shots:receipt["empty_shots"]={"budget":empty_shots,"triggered":empty_trigger,"used":len(shot_ids)}
    if shot_recall:receipt["shot_recall"]={"enabled":True,"roots":shot_ids,
        "recruited":sorted(exploration_members-set(shot_ids)),"exploratory_members":sorted(exploration_members),
        "invitation_attempts":len(attempted)}
    pop.db.execute("INSERT INTO social_episodes_v1 VALUES(?,?,?,?,?)",
        (session,episode,spec_sha,json.dumps(receipt,sort_keys=True,separators=(",",":")),_hash(receipt)))
    return receipt
