"""Six-owner staging contract, gated by independent actual qualification.

No revision/admission/native population execution here. A new peer owns only
the exact qualified material and exposes a local numeric interface. All
existing 25 social-head records remain exact; 11 new relations are neutral.
"""
from itertools import combinations
from .environment import identifier
from .qwen3_fragments import _hash,_hex
from .social_serial import SerialPeer,_cost,require,METRICS,ZERO
from .social_serial_context import native_payload
from .serial_second_readout import SecondSkillCandidate,TAG,CHANNELS,MODES,SOURCES,SEEDS
from .serial_persistent_runtime import _head_pin
from .serial_persistent_perception_revision import PerceptionRevision
from .graph_full_reproduction import architecture
from .reachability_protocol import decode
from .reachability_weights import STEPS,N

CONTRACT="serial-six-owner-qualified-staging-v1"
NEW_OWNER="learned-second"
GATES={"teacher_exact","held_exact","initial_gain","wrong_teacher_control","all_strata_exact",
       "inherited_state_retained","old_majority_retained"}


def qualified(report,seal,*,expected_report_sha256,expected_seal_sha256):
    _hex(expected_report_sha256);_hex(expected_seal_sha256)
    require(_hash(report)==expected_report_sha256 and _hash(seal)==expected_seal_sha256==report["seal_sha256"],
            "six-owner externally pinned qualification")
    require(report["contract"]=="second-skill-native-qualification-v1" and report["status"]=="COMPLETED"
            and report["measurement_pass"] is True and report["qualification_pass"] is True
            and report["population_episodes"]==0 and report["admission_authorized"] is False
            and set(report["gates"])==GATES and all(v is True for v in report["gates"].values())
            and report["actual_isolated_graph_cases"]==1728,
            "six-owner actual positive independent qualification required")
    wanted={f"{s}-{seed}-{m}" for s in SOURCES for seed in SEEDS for m in MODES}
    require(set(report["results"])==set(seal["candidates"])==wanted and
            seal["authority_sha256"]==_hash(seal["authority"])
            and seal["authority"]["perception_revision_sha256"]==report["perception_revision_sha256"]
            and seal["authority"]["held_sha256"]==report["held_sha256"],"six-owner exact qualification controls")
    # Recompute teacher-only selection; never switch on held results.
    eligible=[]
    for src in SOURCES:
        for seed in SEEDS:
            prefix=f"{src}-{seed}-"
            t,i,r=(seal["candidates"][prefix+m]["manifest"]["fit"] for m in MODES)
            if (t["teacher_correct"]==48 and t["teacher_state_retained"]==48
                    and t["teacher_correct"]-i["teacher_correct"]>=8 and r["teacher_correct"]<=24
                    and t["final_sha256"]!=t["initial_sha256"]):
                eligible.append(prefix+"trained")
    require(eligible and report["selected"]==seal["selected"]==eligible[0],"six-owner sealed teacher-only choice")
    name=eligible[0];prefix=name.removesuffix("trained");t,i,r=(report["results"][prefix+m] for m in MODES)
    c=seal["candidates"][name];m=c["manifest"]
    require(c["sha256"]==_hash(m)==t["sha256"] and m["mode"]=="trained" and m["fit"]["teacher_correct"]==48
            and t["teacher_correct"]==48 and t["held_correct"]==48 and t["held_correct"]-i["held_correct"]>=8
            and r["held_correct"]<=24 and len(t["by_stratum"])==3 and all(v==16 for v in t["by_stratum"].values())
            and t["state_retained"]==96 and t["old_majority_retained"]==48
            and m["perception_revision_sha256"]==report["perception_revision_sha256"]
            and m["authority_sha256"]==seal["authority_sha256"],"six-owner recomputed selected competence")
    return c


class SecondSkillPeer(SerialPeer):
    """Own trained scalar output. Interface compatibility is local, not routing."""
    def __init__(self,id,child,report,seal,*,expected_report_sha256,expected_seal_sha256):
        self.id=identifier(id)
        c=qualified(report,seal,expected_report_sha256=expected_report_sha256,expected_seal_sha256=expected_seal_sha256)
        require(type(child) is SecondSkillCandidate and child.sha==c["sha256"] and child.m==c["manifest"],
                "six-owner exact qualified child")
        self.child=child;self.qualification_sha256=expected_report_sha256;self.artifact_sha256=self.identity()

    def identity(self):
        return _hash(["serial-second-skill-peer-v1",self.id,self.child.sha,self.qualification_sha256])

    def ready(self):
        require(self.identity()==self.artifact_sha256,"six-owner peer identity")
        self.child.assert_live()

    def cost(self,payload):
        native_payload(payload)
        if payload[0]!=TAG:return _cost()
        decode(payload[1:])
        shapes,_=architecture(self.child.m["architecture"])
        direct="clip.w" in shapes
        rec=156+2*144+156+2*shapes["sum.w"][0]+(12 if direct else 0)+12
        # Conservative logical tensor payload bound for recurrence, both
        # readouts, factor intermediates, mask and product. Not allocator peak.
        return _cost(native=1,buffers=4*(2*180+STEPS*rec+N*CHANNELS*8+N*8+CHANNELS*8+128))

    def request(self,ws,payload):return None
    def publish(self,ws,payload):return None
    def choose_consent(self,ws,offer,local_scores):return None

    def resolve(self,ws,request,payload):
        c=self.cost(payload)
        if not c["native_forwards"]:return 0.,0,0
        self.ready()
        value=self.child.predict(list(payload))
        require(type(value) is int and value in (0,1),"six-owner learned scalar")
        return float(2*value-1),c["native_forwards"],c["buffer_bytes"]


def expanded_heads(current,owners,new_owner=NEW_OWNER):
    owners=set(owners)
    require(len(owners)==5 and new_owner not in owners
            and set(current)=={(o,p) for o in owners for p in ["",*sorted(owners-{o})]}
            and all(len(w)==32 for w,_,_,_ in current.values()),"six-owner exact current 25 heads")
    neutral=(tuple([0.]*32),0,"","neutral")
    result=dict(current)
    result.update({(o,new_owner):neutral for o in owners})
    result.update({(new_owner,p):neutral for p in ["",*sorted(owners)]})
    require(len(result)==36 and all(result[k]==v for k,v in current.items()),"six-owner strict neutral extension")
    return result


def full_subset_plan(peers,payload):
    """All 64 membership interventions; no old five-owner cap bypass."""
    ids=tuple(sorted(peers));require(len(ids)==6,"six-owner bounded exact topology")
    plans={}
    for n in range(7):
        for group in combinations(ids,n):
            c={**ZERO,"subsets":1,"oracle_calls":1}
            for owner in group:
                for k,v in peers[owner].cost(payload).items():
                    require(k in METRICS and type(v) is int and v>=0,"six-owner bounded local cost")
                    c[k]+=v
            plans[group]=c
    total={k:sum(c[k] for c in plans.values()) for k in METRICS}
    require(len(plans)==64 and total["subsets"]==total["oracle_calls"]==64 and total["owner_steps"]==192,
            "six-owner complete subset budget")
    return total


def plan_six_owner(view,peer,payloads,*,weight_budget_bytes,episode_budget):
    """Exact actual prepared source and qualified child; no admission authority."""
    require(type(view) is PerceptionRevision and type(peer) is SecondSkillPeer and peer.id==NEW_OWNER,
            "six-owner exact prepared view and peer")
    view._check();app=view.app
    require(app._pop is not None and app.resources()["resident_bytes"]==app._required
            and app._current==app._pop._learning_heads
            and peer.child.m["perception_revision_sha256"]==view.pin,
            "six-owner actual prepared source and exact revision")
    require(type(payloads) is list and 1<=len(payloads)<=128 and type(weight_budget_bytes) is int and weight_budget_bytes>0
            and set(episode_budget)==set(METRICS) and all(type(v) is int and v>=0 for v in episode_budget.values()),
            "six-owner explicit host resource caps")
    peer.ready();old=app._pop.cores
    require(peer.id not in old and len(old)==5,"six-owner distinct peer")
    weight=app._required+peer.child.m["weight_bytes"]
    require(weight<=weight_budget_bytes,"six-owner weight cap")
    heads=expanded_heads(app._current,old)
    require(_head_pin(app._current)==view.event["current_heads_sha256"],"six-owner exact prior social heads")
    peers={**old,peer.id:peer};maximum=dict(ZERO)
    for payload in payloads:
        require(str(payload[0]) in view.event["registry"],"six-owner registered payload")
        cost=full_subset_plan(peers,payload)
        maximum={k:max(maximum[k],cost[k]) for k in METRICS}
    require(all(maximum[k]<=episode_budget[k] for k in METRICS),"six-owner full intervention cap")
    view._check()
    return {"contract":CONTRACT,"session":app.session,"prior_population_sha256":view.event["population_sha256"],
            "perception_revision_sha256":view.pin,"prior_checkpoint_sha256":view.event["prior_checkpoint_sha256"],
            "qualification_sha256":peer.qualification_sha256,"candidate_sha256":peer.child.sha,
            "owners":{k:p.artifact_sha256 for k,p in sorted(peers.items())},"old_heads_sha256":_head_pin(app._current),
            "projected_heads_sha256":_head_pin(heads),"old_heads":25,"new_neutral_heads":11,"projected_heads":36,
            "projected_owned_bytes":weight,"weight_budget_bytes":weight_budget_bytes,"full_subset_max":maximum,
            "episode_budget":episode_budget,"payloads_sha256":_hash(payloads),"native_episodes":0,
            "runtime_changed":False,"admission_authorized":False,"learning_authorized":False}
