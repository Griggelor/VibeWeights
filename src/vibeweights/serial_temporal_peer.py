"""Qualified seventh-owner local native ABI and bounded staging.

Separate experimental policy. Does not revise a population or authorize
native population episodes. The existing six-owner policies are unchanged.
"""
import math
from itertools import combinations
from .qwen3_fragments import _hash
from .environment import identifier
from .social_serial import SerialPeer,_cost,require,METRICS,ZERO,normalize_budget
from .social_serial_context import native_payload
from .reachability_protocol import decode
from .serial_temporal_readout import TemporalCandidate,SEEDS,MODES,TAG,STEPS
from .serial_persistent_runtime import _head_pin

CONTRACT="serial-seventh-owner-qualified-staging-v1"
NEW_OWNER="learned-temporal"
QUALIFICATION="24996b23b5d56e5c2e5d7cd91d82167e6a555b42e0936a92d9b39dd5f2055397"
SELECTED="e0ad9593ed01c55caf30873b594a73b0876c99c10a9c2ba9d3d92b08a2c43470"
SEAL="c79d6d3cd7c664e6b1f9ace7a547f785cf81ca0230b7de1d876af18041455eff"
GATES={"selected_all_cases","selected_all_pairs","selected_unreachable","selected_both_families",
       "beats_same_seed_controls","terminal_no_complete_pairs"}
# Logical numeric intermediate traffic upper bound, not allocator peak,
# Python serialization memory, or measured hardware traffic. Each recurrent
# step reserves 2048 FP32 elements, more than all concat, affine, threshold,
# mask and state intermediates; per horizon reserve another 1024 elements;
# readout and export reserve 4096 elements.
LOGICAL_BUFFER_BYTES=4*(2048*sum(range(1,STEPS+1))+1024*STEPS+4096)

def qualified(report,seal):
    require(_hash(report)==QUALIFICATION and _hash(seal)==SEAL==report["seal_sha256"]
            and report["contract"]=="dev230-frozen-independent-topology-qualification-v1"
            and report["status"]=="COMPLETED" and report["measurement_pass"] is True
            and report["qualification_pass"] is True and report["cases"]==158
            and report["training_in_qualification"] is False
            and report["parent_material_accessed"] is False and report["admission_authorized"] is False
            and set(report["scientific"])==GATES and all(v is True for v in report["scientific"].values()),
            "seventh actual external qualification pin")
    cs=seal["candidates"];results=report["results"]
    require(set(cs)==set(results)=={f"{s}-{m}" for s in SEEDS for m in MODES}
            and seal["held_used"] is False and seal["admission_authorized"] is False,
            "seventh complete original controls")
    name=min((k for k in cs if cs[k]["mode"]=="trained"),
             key=lambda k:(-cs[k]["fit"]["teacher_correct"],cs[k]["fit"]["teacher_loss"],k))
    c=cs[name];v=results[name]
    require(name==seal["selected"]==report["selected"]=="227001-trained"
            and c["sha256"]==report["selected_sha256"]==v["candidate_sha256"]==SELECTED
            and c["fit"]["teacher_correct"]==48 and v["correct"]==158
            and v["pairs_correct"]==67 and v["unreachable_correct"]==24
            and all(v["correct"]>results[f"227001-{m}"]["correct"] for m in ("initial","reversed","terminal")),
            "seventh exact teacher-selected competence")
    return c

class TemporalSkillPeer(SerialPeer):
    """Owns the exact independently qualified temporal scalar material."""
    def __init__(self,id,child,report,seal):
        self.id=identifier(id);c=qualified(report,seal)
        require(self.id==NEW_OWNER and type(child) is TemporalCandidate
                and child.sha==c["sha256"] and child.m["fit"]==c["fit"]
                and child.m["mode"]=="trained" and child.m["seed"]==c["seed"]
                and child.m["teacher_sha256"]==seal["teacher_sha256"]
                and child.m["recurrence_sha256"]==seal["recurrence_sha256"]
                and child.m["source_sha256"]==seal["source_sha256"]
                and child.m["authority_sha256"]==seal["authority_sha256"]
                and child.m["weight_bytes"]==99576,"seventh exact qualified child")
        self.child=child;self.qualification_sha256=QUALIFICATION
        self.artifact_sha256=self.identity();self.ready()

    def identity(self):
        return _hash(["serial-temporal-skill-peer-v1",self.id,self.child.sha,self.qualification_sha256])

    def ready(self):
        require(self.identity()==self.artifact_sha256,"seventh peer identity")
        self.child.assert_live()

    def cost(self,payload):
        native_payload(payload)
        if payload[0]!=TAG:return _cost()
        decode(payload[1:])
        return _cost(native=STEPS,buffers=LOGICAL_BUFFER_BYTES)

    def request(self,ws,payload):return None
    def publish(self,ws,payload):return None
    def choose_consent(self,ws,offer,local_scores):return None

    def resolve(self,ws,request,payload):
        require(request is None,"seventh scalar peer has no request")
        c=self.cost(payload)
        if not c["native_forwards"]:return 0.,0,0
        self.ready()
        result=self.child.evaluate_raw([list(payload[1:])])
        require(result["native_batch_forwards"]==c["native_forwards"]==STEPS
                and len(result["predictions"])==len(result["scores"])==1
                and type(result["predictions"][0]) is int and result["predictions"][0] in (0,1)
                and math.isfinite(result["scores"][0]),"seventh measured native forward accounting")
        self.ready()
        return float(2*result["predictions"][0]-1),result["native_batch_forwards"],c["buffer_bytes"]

def expanded_heads(current,owners):
    owners=set(owners)
    require(len(owners)==6 and NEW_OWNER not in owners
            and set(current)=={(o,p) for o in owners for p in ["",*sorted(owners-{o})]}
            and all(len(v[0])==32 and all(math.isfinite(x) for x in v[0]) for v in current.values()),
            "seventh exact old head coverage")
    neutral=(tuple([0.]*32),0,"","neutral")
    result={**current,**{(o,NEW_OWNER):neutral for o in owners},
            **{(NEW_OWNER,p):neutral for p in ["",*sorted(owners)]}}
    require(len(result)==49 and all(result[k]==v for k,v in current.items()),"seventh neutral extension")
    return result

def groups(owners):
    ids=tuple(sorted(owners));require(len(ids)==len(set(ids))==7,"seventh exact diagnostic topology")
    return tuple(g for n in range(8) for g in combinations(ids,n))

def full_subset_plan(peers,payload):
    # Compute each local cost once, then sum for every actual subset.
    require(NEW_OWNER in peers,"seventh local temporal peer")
    members=groups(peers);costs={o:p.cost(payload) for o,p in peers.items()}
    for c in costs.values():
        require(set(c)==set(METRICS)-{"subsets","oracle_calls"} and c["owner_steps"]==1
                and all(type(v) is int and v>=0 for v in c.values()),"seventh local cost contract")
    total={**ZERO,"subsets":len(members),"oracle_calls":len(members)}
    for g in members:
        for o in g:
            for k,v in costs[o].items():total[k]+=v
    require(total["subsets"]==total["oracle_calls"]==128 and total["owner_steps"]==448,
            "seventh full diagnostic coverage")
    return total

def plan(peers,heads,registry,payloads,*,old_owners,old_heads_sha256,episode_budget,weight_budget_bytes):
    require(type(peers.get(NEW_OWNER)) is TemporalSkillPeer
            and {o:p.artifact_sha256 for o,p in peers.items() if o!=NEW_OWNER}==old_owners
            and _head_pin(heads)==old_heads_sha256 and registry.get("26")==17
            and all(v[0][17]==0. for v in heads.values()),"seventh exact prepared inputs")
    budget=normalize_budget(episode_budget)
    require(type(payloads) is list and 1<=len(payloads)<=256 and weight_budget_bytes==1048576,
            "seventh explicit limits")
    for p in peers.values():p.ready()
    h=expanded_heads(heads,old_owners);maximum=dict(ZERO)
    for payload in payloads:
        require(str(payload[0]) in registry,"seventh registered diagnostic payload")
        c=full_subset_plan(peers,payload)
        maximum={k:max(maximum[k],c[k]) for k in METRICS}
    require(all(maximum[k]<=budget[k] for k in METRICS),"seventh diagnostic budget insufficient")
    return {"contract":CONTRACT,"owners":{o:p.artifact_sha256 for o,p in sorted(peers.items())},
            "old_heads_sha256":old_heads_sha256,"projected_heads_sha256":_head_pin(h),
            "projected_heads":49,"new_neutral_heads":13,"payloads_sha256":_hash(payloads),
            "full_subset_max":maximum,"episode_budget":budget,"weight_budget_bytes":weight_budget_bytes,
            "runtime_changed":False,"learning_authorized":False,"admission_authorized":False}
