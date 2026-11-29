import pytest
from vibeweights.abi import ContractError
from vibeweights.fragment_multiport import pack_ports,unpack_ports,MultiPortFragmentCore,MultiPortMemo
from vibeweights.social_learning import SocialFragmentCore
from vibeweights.qwen3_fragments import _hash

@pytest.mark.parametrize('count',[1,2,3,8])
def test_native_port_roundtrip(count):
    parts=tuple((i,i+1,i+2) for i in range(count))
    assert unpack_ports(pack_ports(parts),count)==parts

@pytest.mark.parametrize('payload,count', [((1,2,1,3),1),((2,1),1),((0,),1),((1,True),1),((1,2),3),((1,2),True),((1,-1),1)])
def test_native_port_reject(payload,count):
    with pytest.raises(ContractError):unpack_ports(payload,count)

def test_native_port_budget():
    with pytest.raises(ContractError):pack_ports([[1]*63,[2]*63,[3]])
    with pytest.raises(ContractError):pack_ports([[True]])

def test_reference_memo_uses_only_bound_port_and_checks_identity():
    class Fake(SocialFragmentCore):
        def __init__(self):self.id='a';self.artifact_sha256=_hash('test')
        def assert_live(self):pass
        def contribute(self,tokens):return (float(tokens[0]%2),)
    core=MultiPortFragmentCore(Fake(),port=2,count=3);memo=MultiPortMemo(core)
    assert memo.contribute(pack_ports([[2],[4],[3]]))==(0.,0.,1.)
    assert memo.contribute(pack_ports([[9],[8],[3]]))==(0.,0.,1.)
    assert memo.calls==2 and memo.forwards==1
    assert memo.contribute(pack_ports([[1],[4],[2]]))==(0.,0.,-1.)
    core.port=1
    with pytest.raises(ContractError,match='identity'):memo.contribute(pack_ports([[1],[4],[2]]))
