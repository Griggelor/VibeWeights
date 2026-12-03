"""Explicit experimental graph transport over the existing signed multiport ABI.

Each port independently carries a tagged canonical graph query, or an
incompatible transport (abstention). No task classifier, oracle or learned
routing. Entire DIRECT/TRAINED material is resident or cold, CPU only.
"""
import json
from pathlib import Path
import torch
from .abi import ContractError
from .environment import identifier
from .factory import digest
from .qwen3_fragments import _hash,_hex
from .reachability_protocol import decode
from .reachability_weights import ReachabilityWeights,encode_input,SHAPES as DIRECT_SHAPES,WEIGHT_BYTES as DIRECT_BYTES,STEPS
from .reachability_learned_gates import LearnedReachability,SHAPES as TRAINED_SHAPES,WEIGHT_BYTES as TRAINED_BYTES
from .native_buffer_budget import require_bytes

CONTRACT="graph-native-multiport-v1"
TAG=13
WORKSPACE="Graph explicit workspace"

def graph_part(payload):
    decode(payload)
    if len(payload)>62:raise ContractError("graph port length")
    return (TAG,*payload)

class GraphNativeCore:
    def __init__(self,root,*,expected_sha256,count):
        if type(count) is not int or not 3<=count<=8:raise ContractError("graph native port count")
        self.root=Path(root).resolve();self.material_sha256=_hex(expected_sha256);self.output_width=count;self.device=torch.device("cpu")
        self._kernel=None
        m=self._manifest()
        self.id=identifier(m["id"]);self.kind=m["contract"]
        if self.kind=="direct-recurrent-reachability-v1" and m["recipe"]["variant"]=="direct":
            self._cls=ReachabilityWeights;self._required=DIRECT_BYTES;self._shapes=DIRECT_SHAPES
        elif self.kind=="trained-recurrent-local-gates-v1" and m["recipe"]["mode"]=="trained":
            self._cls=LearnedReachability;self._required=TRAINED_BYTES;self._shapes=TRAINED_SHAPES
        elif self.kind=="graph-full-reproduction-v1":
            from .graph_full_reproduction import GraphDescendantKernel,architecture
            self._cls=GraphDescendantKernel;self._shapes,self._required=architecture(m["architecture"])
            if m["count"]!=count:raise ContractError("graph descendant port binding")
        else:raise ContractError("graph native supported material only")
        self.artifact_sha256=self._identity()
    def _manifest(self):
        try:
            p=self.root/"manifest.json"
            if p.stat().st_size>32768:raise ContractError("graph native manifest bound")
            raw=json.loads(p.read_text(encoding="utf-8"));m=raw["manifest"]
            if set(raw)!={"manifest","sha256"} or raw["sha256"]!=self.material_sha256 or _hash(m)!=self.material_sha256:
                raise ContractError("graph native material pin")
            return m
        except (OSError,ValueError,TypeError,KeyError) as e:raise ContractError("graph native manifest") from e
    def _identity(self):
        return _hash({"contract":CONTRACT,"material_sha256":self.material_sha256,"kind":self.kind,"count":self.output_width,"tag":TAG,"device":str(self.device)})
    @property
    def required_weight_bytes(self):return self._required
    def resident_weight_bytes(self):
        return 0 if self._kernel is None else sum(v.numel()*v.element_size() for v in self._kernel.t.values())
    def release_weights(self):self._kernel=None
    def assert_live(self):
        if self._identity()!=self.artifact_sha256:raise ContractError("graph native identity")
        self._manifest()
        if self._kernel is None:self._kernel=self._cls(self.root,expected_sha256=self.material_sha256)
        self._kernel.assert_live()
        if self.resident_weight_bytes()!=self.required_weight_bytes:raise ContractError("graph native payload accounting")
    def assert_admission(self,cooperation,session,count):
        from .coalition import Cooperation
        identifier(session)
        if not isinstance(cooperation,Cooperation) or count!=self.output_width:raise ContractError("graph native admission")
        if self.kind=="graph-full-reproduction-v1":
            from .graph_full_reproduction import verify_parent_boundary
            verify_parent_boundary(cooperation,session,self._manifest())
        self.assert_live()
    def _parts(self,payload):
        from .fragment_multiport import unpack_ports
        parts=[]
        for p in unpack_ports(payload,self.output_width):
            if p[0]==TAG:
                decode(p[1:]);parts.append(p[1:])
            else:parts.append(None)
        return parts
    def _macs(self,batch):
        s=self._shapes
        def mac(key):return s[key][0]*s[key][1]
        rec=mac("message.w")+mac("sum.w")+(mac("clip.w") if "clip.w" in s else 0)
        return batch*(STEPS*rec+mac("query.w")+mac("read.w"))
    def _workspace(self,batch):
        # Conservative sum of explicit float32 tensors created over the entire
        # invocation: input serialization + stack, concat, affine outputs,
        # activation casts/outputs, recurrence mask products, final readout.
        # Excludes boolean validation temporaries, hash copies and backend.
        s=self._shapes;direct="clip.w" in s
        rec=156+2*144+156+2*s["sum.w"][0]+(12 if direct else 0)+12
        return 4*batch*(2*180+STEPS*rec+24+2*12+1)
    def logical_workload(self,payload):
        n=sum(p is not None for p in self._parts(payload))
        if not n:return {"source":None,"segments":[],"blocks":0,"readout_macs":0}
        return {"source":self.material_sha256,"segments":[],"blocks":0,"readout_macs":0,"dense_macs":self._macs(n)}
    def named_buffer_requirements(self,payload):
        n=sum(p is not None for p in self._parts(payload))
        return {"device":"cpu","boundaries":[[WORKSPACE,self._workspace(n)]] if n else []}
    def contribute(self,payload):
        parts=self._parts(payload);indices=[i for i,p in enumerate(parts) if p is not None]
        if self._kernel is None:raise ContractError("graph native explicit preparation required")
        self.assert_live();out=[0.]*self.output_width
        if not indices:return tuple(out)
        require_bytes(WORKSPACE,self._workspace(len(indices)),None)
        scores=self._kernel.forward(torch.stack([encode_input(parts[i]) for i in indices]))
        for i,v in zip(indices,scores.tolist()):
            if self.kind=="graph-full-reproduction-v1":
                # Same fixed decision threshold as the original standalone
                # reference; mutated scores need not be exactly binary.
                out[i]=1. if v>.5 else -1.
            else:
                if v not in (0.,1.):raise ContractError("graph native binary result")
                out[i]=2.*v-1.
        return tuple(out)
