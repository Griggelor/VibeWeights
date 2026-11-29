from types import SimpleNamespace
import pytest
from vibeweights.abi import ContractError
from vibeweights.logical_workload import measure,compare

class Provider:
    def __init__(self,source,segments,blocks,macs):
        self.row={'source':source,'segments':segments,'blocks':blocks,'readout_macs':macs}
    def logical_workload(self,payload):return self.row

def receipt(*owners):
    return {'payload':[1], 'members':[], 'evaluated_members':list(owners),'core_calls':len(owners)}

def test_fewer_cores_not_evidence_of_lower_native_work():
    sha='a'*64
    p=SimpleNamespace(cores={'a':Provider(sha,[8],6,10),'b':Provider(sha,[8],6,10),
        'c':Provider(sha,[8,8,8],16,60),'d':Provider(sha,[8],6,10)})
    pair={'family':'rare','parents':{'receipt':receipt('a','b')},'candidate':{'receipt':receipt('c')}}
    r=compare(p,[pair],'parents','candidate')
    assert r['complete'] and not r['no_increase']
    assert r['families']['rare']['parents']['native'][sha]['token_block_visits']==96
    assert r['families']['rare']['candidate']['native'][sha]['token_block_visits']==384
    pair['candidate']['receipt']=receipt('d')
    assert compare(p,[pair],'parents','candidate')['no_increase']

def test_unknown_provider_and_different_native_source_fail_closed():
    p=SimpleNamespace(cores={'a':Provider('a'*64,[8],6,10),'b':Provider('b'*64,[1],1,1),'u':object()})
    pair={'family':'f','a':{'receipt':receipt('a')},'b':{'receipt':receipt('b')}}
    assert not compare(p,[pair],'a','b')['no_increase']
    pair['b']['receipt']=receipt('u')
    r=compare(p,[pair],'a','b')
    assert not r['complete'] and not r['no_increase']
    with pytest.raises(ContractError):measure(p,{'payload':[1],'members':['a'],'core_calls':2})
