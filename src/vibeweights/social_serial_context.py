"""Contextual participation and producer consent from genuine pair evidence.

Both graph transport symbols carry the same raw numerical graph ABI. Neither
native kernel receives the context tag or desired answer. The tag is only
perceptual input to local experiential heads. Unknown transport abstains.
"""
from collections import Counter
from dataclasses import dataclass
from .environment import identifier
from .abi import ContractError

from .social_serial import require,_cost,SerialPeer
from .social_serial_consent import ConsentGraphPeer,ConsentWspPeer
from .serial_workspace import WorkspaceLimits
from .reachability_protocol import decode
from .qwen3_fragments import _hash

TAGS=(21,22)
INACTIVE=98


def native_payload(payload):
    require(type(payload) in (tuple,list) and 2<=len(payload)<=128 and
        all(type(v) is int and 0<=v<=1000000 for v in payload),"context numeric transport")
    if payload[0] in TAGS:
        raw=tuple(payload[1:]);decode(raw);return raw
    # No task interpretation or owner selection: both peers reject an
    # unsupported transport identically. Its content is opaque.
    return None


def limits(payload,*,receivers=2):
    raw=native_payload(payload);n=decode(raw)[0] if raw is not None else 1
    require(receivers in (2,3),"context receiver limit")
    return WorkspaceLimits(offers=1,requests=receivers,events=receivers+3,width=n,published_bytes=4*n)


class ContextGraphPeer(ConsentGraphPeer):
    def identity(self):
        return _hash(["social-context-graph-v1",self.id,self.core.artifact_sha256,list(TAGS)])

    def cost(self,payload):
        raw=native_payload(payload)
        return super().cost(raw) if raw is not None else _cost()

    def publish(self,ws,payload):
        raw=native_payload(payload)
        return super().publish(ws,raw) if raw is not None else None

    def resolve(self,ws,request,payload):
        # GraphStatePeer.resolve calls self.cost, so account using the
        # original tagged transport, not a second decode of raw graph data.
        c=self.cost(payload);return 0.,c["native_forwards"],c["buffer_bytes"]


class ContextWspPeer(ConsentWspPeer):
    def identity(self):
        return _hash(["social-context-wsp-v1",self.id,self.receiver.provenance,self.bridge.sha,list(TAGS)])

    def cost(self,payload):
        raw=native_payload(payload)
        return super().cost(raw) if raw is not None else _cost()

    def request(self,ws,payload):
        raw=native_payload(payload)
        return super().request(ws,raw) if raw is not None else None

    def resolve(self,ws,request,payload):
        raw=native_payload(payload)
        return super().resolve(ws,request,raw) if raw is not None else (0.,0,0)


@dataclass(frozen=True)
class ArchivedContextWspPeer(SerialPeer):
    """Identity only: no kernel, receiver, bridge, or implicit load path."""
    id: str
    artifact_sha256: str
    required_bytes: int

    def __post_init__(self):
        identifier(self.id)
        require(type(self.artifact_sha256) is str and len(self.artifact_sha256)==64 and
            all(c in "0123456789abcdef" for c in self.artifact_sha256) and
            type(self.required_bytes) is int and 0<self.required_bytes<2**30,
            "context archived descriptor")

    def _blocked(self,*args,**kwargs):
        raise ContractError("context archived peer has no executable material")

    ready=cost=request=publish=resolve=consent=choose_consent=contribute=_blocked


def validate_population(pop,*,receivers=2):
    kinds=Counter(type(c) for c in pop.cores.values())
    ordinary=Counter({ContextGraphPeer:1,ContextWspPeer:receivers})
    archived=Counter({ContextGraphPeer:1,ContextWspPeer:2,ArchivedContextWspPeer:1})
    require(receivers in (2,3) and pop.output_width==1 and
        (kinds==ordinary or (receivers==3 and kinds==archived)),"context reference population")
    peers=[c for c in pop.cores.values() if type(c) is ContextWspPeer]
    require(len({id(c.receiver) for c in peers})==len(peers) and
        len({id(c.bridge) for c in peers})==len(peers),"context independent receiver material")


def activation_targets(group,partner_credit):
    """Learn participation potential, not mere indispensability in one group.

    A verified actual pair is positive evidence for each endpoint. Negative
    evidence requires a better verified alternative; an endpoint with any
    verified pair is not punished for other failed pairs. No evidence is
    neutral. The original full-removal marginal remains separately recorded.
    """
    evidence={k:[] for k in group}
    for owner,peers in partner_credit.items():
        require(owner in evidence,"context credit owner")
        for peer,credit in peers.items():
            require(peer in evidence and peer!=owner and credit in (-1.,0.,1.),"context credit peer")
            evidence[owner].append(credit);evidence[peer].append(credit)
    return {k:(1. if 1. in v else -1. if -1. in v else 0.) for k,v in evidence.items()}


def impulse(payload,mode):
    native_payload(payload)
    if mode=="constant":return [1.]
    require(mode=="histogram","context impulse mode")
    # Identical generic hash transform for all leading symbols, no owner ID
    # or explicit tag-to-competence mapping.
    bins=[0.]*32
    bins[int(_hash(["leading-symbol-v1",payload[0]])[:8],16)%32]=1.
    return bins
