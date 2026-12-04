"""Three separately owned native peers in the existing causal social runtime.

Transport compatibility is local to each peer. No task/owner mapping in the
phase executor, no oracle or impulse passed to peer methods. Three ports
with inactive or unsupported input abstention; no general multi-hop yet.
"""
from collections import Counter
import torch

from .serial_workspace import WorkspaceLimits
from .social_serial import SerialPeer,GraphStatePeer,WspStatePeer,require,_cost
from .fragment_multiport import unpack_ports
from .graph_native_core import TAG as GRAPH_TAG
from .graph_wsp_serial import TAG as SERIAL_TAG,SLOT
from .reachability_protocol import decode
from .reachability_weights import encode_input
from .looped_wsp import LoopedParityCore
from .environment import identifier
from .qwen3_fragments import _hash

WIDTH=3
INACTIVE=99
ALPHABET=(0,1)


def validate_payload(payload):
    parts=unpack_ports(payload,WIDTH)
    for p in parts:
        if p[0] in (GRAPH_TAG,SERIAL_TAG):decode(p[1:])
    return parts


def limits(payload):
    parts=validate_payload(payload)
    n=[decode(p[1:])[0] for p in parts if p[0]==SERIAL_TAG]
    return WorkspaceLimits(offers=max(1,len(n)),requests=max(1,len(n)),events=max(1,4*len(n)),
        width=max(n,default=1),published_bytes=max(1,4*sum(n)))


def parts_for(payload,tag):
    return [(i,p[1:],decode(p[1:])[0]) for i,p in enumerate(validate_payload(payload)) if p[0]==tag]


def port(i):return f"port-{i}"


class MixedGraphPeer(GraphStatePeer):
    output_width=WIDTH

    def identity(self):
        return _hash(["social-mixed-graph-v1",self.id,self.core.artifact_sha256,WIDTH,GRAPH_TAG,SERIAL_TAG])

    def cost(self,payload):
        direct=parts_for(payload,GRAPH_TAG);serial=parts_for(payload,SERIAL_TAG)
        # Each query gets its own actual forward, bounded per explicit buffer.
        return _cost(native=len(direct)+len(serial),buffers=self.core._workspace(1)*(len(direct)+len(serial)),
            activation=4*sum(n for _,_,n in serial),events=2*len(serial))

    def publish(self,ws,payload):
        offers=[]
        for i,p,n in parts_for(payload,SERIAL_TAG):
            state=self.core._kernel.forward(encode_input(p)[None,:],return_state=True)[0,:n]
            offers.append(ws.publish(self.id,port=port(i),space=SLOT,revision=1,width=n,validity="VALID",value=state))
        return offers

    def consent(self,ws,offers):
        for offer in offers:
            choices=ws.compatible_requests(self.id,offer)
            if len(choices)==1:ws.grant(self.id,offer,choices[0])

    def resolve(self,ws,request,payload):
        out=[0.]*WIDTH
        for i,p,n in parts_for(payload,GRAPH_TAG):
            v=float(self.core._kernel.forward(encode_input(p)[None,:])[0])
            require(v in (0.,1.),"mixed graph native result")
            out[i]=2*v-1.
        c=self.cost(payload)
        return out,c["native_forwards"],c["buffer_bytes"]


class MixedWspPeer(WspStatePeer):
    output_width=WIDTH

    def identity(self):
        return _hash(["social-mixed-wsp-state-v1",self.id,self.receiver.provenance,self.bridge.sha,WIDTH,SERIAL_TAG])

    def cost(self,payload):
        parts=parts_for(payload,SERIAL_TAG)
        return _cost(native=2*len(parts),buffers=sum(8*n*13+self.receiver.cache_payload_bytes(n+1,n)
            for _,_,n in parts),events=2*len(parts))

    def request(self,ws,payload):
        return [(i,n,ws.request(self.id,port=port(i),space=SLOT,revision=1,width=n))
            for i,_,n in parts_for(payload,SERIAL_TAG)]

    def resolve(self,ws,requests,payload):
        out=[0.]*WIDTH;forwards=0;buffers=0
        for i,n,r in requests:
            offer=ws.granted_offer(self.id,r)
            if offer is None:continue
            state=ws.consume(self.id,offer,r)
            cap=self.receiver.cache_payload_bytes(n+1,n)
            result=self.receiver.forward_embeddings(self.bridge.forward(state),cache_budget_bytes=cap)
            require(result["id"] in (0,1) and result["tokens"]==n+1 and result["loops"]==n,"mixed serial result")
            out[i]=float(2*result["id"]-1);forwards+=2;buffers+=8*n*13+cap
        return out,forwards,buffers


class MixedParityPeer(SerialPeer):
    output_width=WIDTH

    def __init__(self,id,kernel):
        self.id=identifier(id)
        require(type(kernel) is LoopedParityCore and kernel.backend=="torch" and kernel.device.type=="cpu",
            "mixed parity owner")
        self.kernel=kernel;self.artifact_sha256=self.identity()

    def identity(self):
        return _hash(["social-mixed-parity-v1",self.id,self.kernel.provenance,WIDTH,list(ALPHABET)])

    def ready(self):
        require(self.identity()==self.artifact_sha256 and self.kernel.parameter_bytes()==self.kernel.required_weight_bytes,
            "mixed parity explicit preparation")
        self.kernel.assert_live()

    def represent(self,payload):
        return [(i,(2,*p)) for i,p in enumerate(validate_payload(payload)) if all(v in ALPHABET for v in p)]

    def cost(self,payload):
        parts=self.represent(payload)
        return _cost(native=len(parts),buffers=sum(self.kernel.cache_payload_bytes(len(p),len(p)-1) for _,p in parts))

    def request(self,ws,payload):return None
    def publish(self,ws,payload):return None
    def consent(self,ws,offer):pass

    def resolve(self,ws,request,payload):
        out=[0.]*WIDTH;forwards=0;buffers=0
        for i,p in self.represent(payload):
            cap=self.kernel.cache_payload_bytes(len(p),len(p)-1)
            r=self.kernel.forward(p,cache_budget_bytes=cap)
            require(r["id"] in (0,1) and r["tokens"]==len(p) and r["loops"]==len(p)-1,"mixed parity result")
            out[i]=float(2*r["id"]-1);forwards+=1;buffers+=cap
        return out,forwards,buffers


def validate_population(pop):
    require(pop.output_width==WIDTH and Counter(type(c) for c in pop.cores.values())==
        Counter({MixedGraphPeer:1,MixedWspPeer:1,MixedParityPeer:1}),"mixed causal population")
    g=next(c for c in pop.cores.values() if type(c) is MixedGraphPeer)
    w=next(c for c in pop.cores.values() if type(c) is MixedWspPeer)
    p=next(c for c in pop.cores.values() if type(c) is MixedParityPeer)
    require(w.receiver is not p.kernel and g.core.output_width==WIDTH,"mixed private native material")
