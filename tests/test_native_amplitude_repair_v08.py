import sys
from pathlib import Path
import torch
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_native_amplitude_repair as m
from vibeweights.abi import ContractError

def test_fixed_native_interpolation_endpoints_and_independent_storage():
    p=torch.tensor([[1.,2.],[3.,4.]],dtype=torch.bfloat16)
    c=torch.tensor([[2.,4.],[1.,8.]],dtype=torch.bfloat16)
    before=p.clone();w=[m.scaled(p,c,a) for a in m.SCALES.values()]
    assert torch.equal(w[0],p) and torch.equal(w[-1],c)
    assert all(x.data_ptr()!=p.data_ptr() for x in w)
    assert torch.equal(w[1],(p.float()+.25*(c.float()-p.float())).to(p.dtype))
    assert torch.equal(p,before)
    with pytest.raises(ContractError):m.scaled(p,c,.75)
def test_fresh_matched_opposite_world_criteria():
    a,b=(m.cohort(w) for w in 'ab')
    assert len(a)==7 and [r['question'] for r in a]==[r['question'] for r in b]
    assert all(x['criterion']!=y['criterion'] for x,y in zip(a[:3],b[:3],strict=True))
    assert all(x['criterion']==y['criterion'] for x,y in zip(a[3:],b[3:],strict=True))
    assert all(not any(v in x['question'] for v in m.VALUES.values()) for x in a)
