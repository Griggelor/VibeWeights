"""Experimental constructed-core bridge for the existing numeric ABI.

All ports use exactly the same alphabet mapping. A nonrepresentable segment
abstains; this is a transport compatibility constraint, not a goal classifier.
No task name, impulse, oracle, preferred port, or routing decision is accepted.
"""
import re
from .abi import ContractError
from .environment import identifier
from .coalition import Cooperation
from .qwen3_fragments import _hash
from .fragment_multiport import unpack_ports
from .looped_wsp import LoopedParityCore,pinned_file

CONTRACT="constructed-numeric-multiport-v1"

class LoopedPortCore:
    def __init__(self,id,kernel,*,count,alphabet,transport_sha256):
        if (type(kernel) is not LoopedParityCore or type(count) is not int or not 3<=count<=8
            or type(alphabet) not in (tuple,list) or len(alphabet)!=2
            or any(type(t) is not int or not 0<=t<=1000000 for t in alphabet)
            or len(set(alphabet))!=2 or type(transport_sha256) is not str
            or not re.fullmatch("[0-9a-f]{64}",transport_sha256)):
            raise ContractError("constructed core transport")
        self.id=identifier(id);self._kernel=kernel;self.output_width=count
        self.alphabet=tuple(alphabet);self.transport_sha256=transport_sha256
        self.artifact_sha256=self._identity();self.assert_live()

    def _identity(self):
        return _hash({"contract":CONTRACT,"source":self._kernel.provenance,
                      "output_width":self.output_width,"alphabet":list(self.alphabet),
                      "transport_sha256":self.transport_sha256})

    def assert_live(self):
        if self._identity()!=self.artifact_sha256:
            raise ContractError("constructed core changed")
        self._kernel.assert_live()

    def assert_admission(self,cooperation,session,count):
        identifier(session)
        if not isinstance(cooperation,Cooperation) or count!=self.output_width:
            raise ContractError("constructed core admission")
        self.assert_live()
        # Verify the original pinned files on explicit admission, not merely
        # an arbitrary callable claiming to be a constructed expert.
        for name in ("weights/networks/parity.json","weights/networks/parity.npz","LICENSE"):
            pinned_file(self._kernel._root,name)

    def _represent(self,payload):
        parts=unpack_ports(payload,self.output_width)
        mapping={t:i for i,t in enumerate(self.alphabet)}
        return [tuple([2]+[mapping[t] for t in part]) if all(t in mapping for t in part) else None
                for part in parts]

    def contribute(self,payload):
        self.assert_live();result=[]
        for tokens in self._represent(payload):
            if tokens is None:result.append(0.);continue
            # The entire solution comes from published neural weights.
            bit=self._kernel.forward(tokens)["id"]
            if bit not in (0,1):raise ContractError("constructed core numeric output")
            result.append(2.*bit-1.)
        return tuple(result)

    def named_buffer_requirements(self,payload):
        parts=[p for p in self._represent(payload) if p is not None]
        return {"device":str(self._kernel.device),"boundaries":[
            ["LoopedWSP K/V cache",self._kernel.cache_payload_bytes(len(p),len(p)-1)] for p in parts]}

    def logical_workload(self,payload):
        parts=[p for p in self._represent(payload) if p is not None]
        if not parts:return {"source":None,"segments":[],"blocks":0,"readout_macs":0}
        # Different segment lengths imply different recurrent depths.
        return {"source":self._kernel.provenance["weights_sha256"],
                "segments":[len(p) for p in parts],"blocks":0,
                "segment_blocks":[len(p)-1 for p in parts],"readout_macs":12*len(parts)}
