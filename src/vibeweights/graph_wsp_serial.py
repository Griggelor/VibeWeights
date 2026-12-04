"""Private managed serial graph/WSP owner with single-use typed activation.

The social scheduler still sees ONE owner. This is a fixed serial topology,
not dynamic partner negotiation. Each component's real work is accounted
separately. No shared material instances or cross-episode activation state.
"""
import torch
from pathlib import Path
from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash,_hex
from .graph_native_core import GraphNativeCore,WORKSPACE
from .reachability_protocol import decode
from .reachability_weights import encode_input,STEPS
from .looped_wsp import LoopedParityCore
from .graph_wsp_stitch import Stitch
from .native_buffer_budget import require_bytes

TAG=14
CONTRACT="graph-wsp-serial-multiport-v1"
SLOT="graph-reachability-state-fp32-v1"

def serial_part(payload):
    decode(payload)
    if len(payload)>62:raise ContractError("serial graph port length")
    return (TAG,*payload)

class ActivationSlot:
    """Scoped single-producer/single-consumer state; no persisted data cache."""
    def __init__(self,*,scope,producer,consumer,n,limit):
        self.scope=_hex(scope);self.producer=_hex(producer);self.consumer=_hex(consumer)
        if type(n) is not int or not 2<=n<=12 or type(limit) is not int or limit<4*n:
            raise ContractError("activation slot cap")
        self.n=n;self._state=None;self._receipt=None;self._consumed=False
    def publish(self,state,*,producer,scope):
        if (producer!=self.producer or scope!=self.scope or self._state is not None or self._consumed
            or not isinstance(state,torch.Tensor) or state.device.type!="cpu" or state.dtype!=torch.float32
            or state.shape!=(self.n,) or not torch.isfinite(state).all()):
            raise ContractError("activation publication")
        self._state=state.detach().clone()
        self._receipt={"contract":SLOT,"scope":self.scope,"producer":producer,"consumer":self.consumer,
            "revision":1,"shape":[self.n],"bytes":4*self.n,"value_sha256":_hash(self._state.tolist())}
    def consume(self,*,consumer,scope):
        if (consumer!=self.consumer or scope!=self.scope or self._state is None or self._consumed
            or _hash(self._state.tolist())!=self._receipt["value_sha256"]):
            raise ContractError("activation consumption")
        state=self._state;self._state=None;self._consumed=True
        return state
    def receipt(self):
        if not self._consumed:raise ContractError("activation not consumed")
        return dict(self._receipt)

class GraphWspSerialCore:
    def __init__(self,id,graph_root,*,graph_sha256,wsp_root,bridge_root,bridge_sha256,count):
        self.id=identifier(id);self.device=torch.device("cpu");self.output_width=count
        self.graph=GraphNativeCore(graph_root,expected_sha256=graph_sha256,count=count)
        if self.graph.kind not in ("direct-recurrent-reachability-v1","trained-recurrent-local-gates-v1"):
            raise ContractError("serial graph source contract")
        # Existing WSP constructor verifies pinned source and transiently
        # loads it; immediately release to expose an explicitly cold owner.
        self.wsp=LoopedParityCore(wsp_root,device="cpu")
        self.bridge_root=Path(bridge_root).resolve();self.bridge_sha256=_hex(bridge_sha256)
        self.bridge=Stitch(self.bridge_root,expected_sha256=self.bridge_sha256,receiver=self.wsp)
        if self.bridge.m["mode"]!="paired":raise ContractError("serial bridge material")
        self.artifact_sha256=self._identity();self._required=self.graph.required_weight_bytes+self.wsp.required_weight_bytes+96
        self.release_weights()
    def _identity(self):
        return _hash({"contract":CONTRACT,"id":self.id,"graph":self.graph.artifact_sha256,
            "receiver":self.wsp.provenance,"bridge":self.bridge_sha256,"count":self.output_width,"tag":TAG,"device":str(self.device)})
    @property
    def required_weight_bytes(self):return self._required
    def resident_weight_bytes(self):
        return self.graph.resident_weight_bytes()+self.wsp.parameter_bytes()+(0 if self.bridge is None else sum(v.numel()*v.element_size() for v in self.bridge.t.values()))
    def release_weights(self):
        self.graph.release_weights();self.wsp.release_weights();self.bridge=None
    def assert_live(self):
        if self._identity()!=self.artifact_sha256:raise ContractError("serial owner identity")
        self.graph.assert_live();self.wsp.assert_live()
        if self.bridge is None:self.bridge=Stitch(self.bridge_root,expected_sha256=self.bridge_sha256,receiver=self.wsp)
        self.bridge.assert_live()
        if self.bridge.m["mode"]!="paired" or self.resident_weight_bytes()!=self.required_weight_bytes:
            raise ContractError("serial resident material")
    def assert_admission(self,cooperation,session,count):
        if count!=self.output_width:raise ContractError("serial admission width")
        self.graph.assert_admission(cooperation,session,count);self.assert_live()
    def _parts(self,payload):
        from .fragment_multiport import unpack_ports
        out=[]
        for i,p in enumerate(unpack_ports(payload,self.output_width)):
            if p[0]==TAG:
                n,*_=decode(p[1:]);out.append((i,p[1:],n))
        return out
    def _workspace(self,parts):
        # Conservative sum of graph FP32 explicit allocations plus per-port
        # slot copy and FP64 bridge input/product/output. No physical peak.
        return self.graph._workspace(len(parts))+sum(4*n+8*n*(1+6+6) for _,_,n in parts)
    def named_buffer_requirements(self,payload):
        parts=self._parts(payload)
        if not parts:return {"device":"cpu","boundaries":[]}
        return {"device":"cpu","boundaries":[[WORKSPACE,self._workspace(parts)]]+
            [["LoopedWSP K/V cache",self.wsp.cache_payload_bytes(n+1,n)] for _,_,n in parts]}
    def logical_workload(self,payload):
        parts=self._parts(payload)
        if not parts:return {"source":None,"segments":[],"blocks":0,"readout_macs":0}
        s=self.graph._shapes
        rec=self.graph._macs(len(parts))-len(parts)*(s["query.w"][0]*s["query.w"][1]+s["read.w"][0]*s["read.w"][1])
        return {"components":[{"source":self.graph.material_sha256,"segments":[],"blocks":0,"readout_macs":0,"dense_macs":rec},
            {"source":self.bridge_sha256,"segments":[],"blocks":0,"readout_macs":0,"dense_macs":6*sum(n for _,_,n in parts)},
            {"source":self.wsp.provenance["weights_sha256"],"segments":[n+1 for _,_,n in parts],"blocks":0,
                "segment_blocks":[n for _,_,n in parts],"readout_macs":12*len(parts)}]}
    def contribute(self,payload):
        if self.bridge is None or self.resident_weight_bytes()!=self.required_weight_bytes:
            raise ContractError("serial explicit preparation required")
        self.assert_live();out=[0.]*self.output_width;parts=self._parts(payload)
        if not parts:return tuple(out)
        require_bytes(WORKSPACE,self._workspace(parts),None)
        states=self.graph._kernel.forward(torch.stack([encode_input(p) for _,p,_ in parts]),return_state=True)
        for row,(i,p,n) in zip(states,parts):
            scope=_hash([self.artifact_sha256,list(payload),i])
            slot=ActivationSlot(scope=scope,producer=self.graph.artifact_sha256,consumer=self.bridge_sha256,n=n,limit=4*n)
            slot.publish(row[:n],producer=self.graph.artifact_sha256,scope=scope)
            activation=self.bridge.forward(slot.consume(consumer=self.bridge_sha256,scope=scope))
            result=self.wsp.forward_embeddings(activation)
            if result["id"] not in (0,1) or result["tokens"]!=n+1 or result["loops"]!=n:
                raise ContractError("serial recurrence result")
            slot.receipt() # verify consumed, then discard with invocation
            out[i]=2.*result["id"]-1.
        return tuple(out)
