"""Bounded multi-port native-token reference ABI, independent of social heads.

This is not a universal semantic ABI. A port is an explicit transport
contract, not a feature or training target of any participation head.
The legacy two-port contract and its evidence remain untouched.
"""
from .abi import ContractError
from .qwen3_fragments import _hash
from .social_learning import SocialFragmentCore

def pack_ports(parts):
    if type(parts) not in (tuple,list) or not 1<=len(parts)<=8:
        raise ContractError('multi-port count')
    payload=[]
    for part in parts:
        if type(part) not in (list,tuple) or not 1<=len(part)<=63 or any(type(t) is not int or not 0<=t<=1000000 for t in part):
            raise ContractError('multi-port tokens')
        payload.extend((len(part),*part))
    if len(payload)>128:raise ContractError('multi-port budget')
    return tuple(payload)

def unpack_ports(payload,count):
    if type(count) is not int or not 1<=count<=8 or type(payload) not in (list,tuple) or not 2<=len(payload)<=128:
        raise ContractError('multi-port payload')
    if any(type(t) is not int or not 0<=t<=1000000 for t in payload):
        raise ContractError('multi-port tokens')
    parts=[];i=0
    for _ in range(count):
        if i>=len(payload) or not 1<=payload[i]<=63 or i+1+payload[i]>len(payload):
            raise ContractError('multi-port boundary')
        n=payload[i];parts.append(tuple(payload[i+1:i+1+n]));i+=1+n
    if i!=len(payload):raise ContractError('multi-port trailing input')
    return tuple(parts)

class MultiPortFragmentCore:
    def __init__(self,core,*,port,count):
        if not isinstance(core,SocialFragmentCore) or type(count) is not int or not 1<=count<=8 or type(port) is not int or not 0<=port<count:
            raise ContractError('multi-port core contract')
        self._core=core;self.id=core.id;self.port=port;self.output_width=count
        self.artifact_sha256=self._identity()
    def _identity(self):
        return _hash({'contract':'fragment-multiport-v1','core':self._core.artifact_sha256,
                      'port':self.port,'count':self.output_width})
    def assert_live(self):
        if self._identity()!=self.artifact_sha256:raise ContractError('multi-port identity changed')
        self._core.assert_live()
    def assert_admission(self,cooperation,session,genesis_sha):
        from .multiport_usage import CONTRACT
        expert=self._core._expert;proof=expert.m.get('usage_evidence')
        if (not proof or proof.get('contract')!=CONTRACT or proof.get('session')!=session
            or proof.get('population_sha256')!=genesis_sha or proof.get('port')!=self.port
            or proof.get('output_width')!=self.output_width or expert._evidence_store is not cooperation
            or expert.m['report'].get('admitted') is not True):
            raise ContractError('social growth requires admitted multiport usage')
        self.assert_live()
    def logical_workload(self,payload):
        tokens=unpack_ports(payload,self.output_width)[self.port]
        encoder=self._core._expert.encoder
        return {'source':encoder.ref['store_sha256'],'segments':[len(tokens)],
                'blocks':0 if encoder.mode=='embedding-only' else encoder.stop,
                'readout_macs':encoder.store.config.hidden_size}
    def contribute(self,payload):
        self.assert_live()
        bit,=self._core.contribute(unpack_ports(payload,self.output_width)[self.port])
        if bit not in (0.,1.):raise ContractError('multi-port bit')
        v=[0.]*self.output_width;v[self.port]=2*bit-1.
        return tuple(v)

class MultiPortMemo:
    """Offline exact-input cache, not production residency."""
    def __init__(self,core):
        if not isinstance(core,MultiPortFragmentCore):raise ContractError('multi-port memo core')
        self._core=core;self.id=core.id;self.output_width=core.output_width
        self.artifact_sha256=core.artifact_sha256;self.cache={};self.calls=0;self.forwards=0
    def logical_workload(self,payload):
        # Uncached equivalent, independent of incidental offline memo hits.
        return self._core.logical_workload(payload)
    def contribute(self,payload):
        self._core.assert_live()
        if self.artifact_sha256!=self._core.artifact_sha256:raise ContractError('multi-port memo identity')
        tokens=unpack_ports(payload,self.output_width)[self._core.port]
        self.calls+=1
        if tokens not in self.cache:
            self.forwards+=1;v=self._core.contribute(payload)
            if len(self.cache)<128:self.cache[tokens]=v
            return v
        return self.cache[tokens]
