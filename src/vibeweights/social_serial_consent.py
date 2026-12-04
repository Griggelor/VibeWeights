"""Local producer consent under competing typed receiver requests.

A producer ranks compatible requests by its own frozen experiential head.
The workspace continues to enforce scope, type, grant and single use; it
does not rank peers. All partner feedback is from actual pair interventions.
This experimental three-peer reference includes a deliberately swapped
bridge as a compatible but potentially harmful control, never admission.
"""
from collections import Counter
import math

from .social_serial import GraphStatePeer,WspStatePeer,require
from .environment import identifier
from .graph_wsp_stitch import Stitch
from .looped_wsp import LoopedParityCore
from .qwen3_fragments import _hash


def rank(candidates):
    require(type(candidates) is list and all(type(c) is dict and set(c)=={"request","peer","score"}
        and type(c["request"]) is str and type(c["peer"]) is str and
        type(c["score"]) in (int,float) and math.isfinite(c["score"]) for c in candidates),
        "consent local candidate schema")
    require(len({c["request"] for c in candidates})==len(candidates),"consent duplicate request")
    # Deterministic tie break only; assignments are counterbalanced in the
    # actual experiment. No bridge mode, expected result or oracle input.
    return sorted(candidates,key=lambda c:(-c["score"],c["peer"],c["request"]))


class ConsentGraphPeer(GraphStatePeer):
    def identity(self):
        return _hash(["social-consent-graph-v1",self.id,self.core.artifact_sha256])

    def choose_consent(self,ws,offer,local_scores):
        if offer is None:return None
        requests=ws.requests(self.id)
        candidates=rank([{"request":r,"peer":requests[r]["receiver"],
            "score":local_scores[requests[r]["receiver"]]} for r in ws.compatible_requests(self.id,offer)])
        chosen=candidates[0] if candidates else None
        if chosen is not None:ws.grant(self.id,offer,chosen["request"])
        return {"owner":self.id,"offer":offer,"candidates":candidates,"chosen":chosen}


class ConsentWspPeer(WspStatePeer):
    def __init__(self,id,receiver,bridge):
        self.id=identifier(id)
        require(type(receiver) is LoopedParityCore and receiver.backend=="torch" and receiver.device.type=="cpu"
            and type(bridge) is Stitch and bridge.m["mode"] in ("paired","swapped")
            and bridge.m["receiver"]==receiver.provenance["weights_sha256"],"consent reference receiver")
        self.receiver=receiver;self.bridge=bridge;self.artifact_sha256=self.identity()

    def identity(self):
        return _hash(["social-consent-wsp-v1",self.id,self.receiver.provenance,self.bridge.sha])

    def choose_consent(self,ws,offer,local_scores):return None


def validate_population(pop):
    require(pop.output_width==1 and Counter(type(c) for c in pop.cores.values())==
        Counter({ConsentGraphPeer:1,ConsentWspPeer:2}),"consent reference population")
    receivers=[c for c in pop.cores.values() if type(c) is ConsentWspPeer]
    require(receivers[0].receiver is not receivers[1].receiver and
        receivers[0].bridge is not receivers[1].bridge,"consent independently owned receiver material")
    # Modes deliberately not used to assign preference or restrict which
    # owner is preferred. Even two identical paired receivers are allowed.


def pair_credit(pop,group,results,empty):
    """Distinguish pair competence from full-group indispensability.

    Only owners that published actual offers can learn local partner trust.
    Compare real producer+recipient pair evidence, not guessed contributions.
    If no verified alternative exists, do not infer harmfulness from failure.
    """
    credit={}
    for owner in group:
        peers={}
        for peer in group:
            if owner==peer:continue
            row=results[tuple(sorted((owner,peer)))]
            decisions=[d for d in row["consent"] if d["owner"]==owner and
                d["chosen"] is not None and d["chosen"]["peer"]==peer]
            if decisions:peers[peer]=row["assessment"]
        if peers:
            successful={k for k,v in peers.items() if v["verified"] and not empty["verified"] and v["utility"]>empty["utility"]}
            # Reward each independently verified pair, even when the second
            # receiver is redundant in the current full coalition.
            credit[owner]={k:1. if k in successful else (-1. if successful and
                not v["verified"] and any(peers[j]["utility"]>v["utility"] for j in successful) else 0.)
                for k,v in peers.items()}
    return credit


def verify_decisions(decisions,receipt):
    grants=receipt["grants"];seen=set()
    for d in decisions:
        require(d["offer"] not in seen and d["offer"] in receipt["offers"],"consent historical offer")
        seen.add(d["offer"]);o=receipt["offers"][d["offer"]]
        require(o["producer"]==d["owner"] and rank(d["candidates"])==d["candidates"],"consent historical local rank")
        compatible={r for r,q in receipt["requests"].items() if q["receiver"]!=o["producer"] and
            o["validity"]=="VALID" and all(o[k]==q[k] for k in ("scope","port","space","revision","shape","dtype"))}
        require({c["request"] for c in d["candidates"]}==compatible and
            all(receipt["requests"][c["request"]]["receiver"]==c["peer"] for c in d["candidates"]),
            "consent historical candidates")
        want=d["candidates"][0] if d["candidates"] else None
        require(d["chosen"]==want and grants.get(d["offer"])==(want["request"] if want else None),
            "consent historical choice")
    require(seen==set(receipt["offers"]),"consent historical complete offers")
