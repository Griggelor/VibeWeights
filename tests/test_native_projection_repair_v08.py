import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.native_projection_repair import repair
from vibeweights.native_full_material import tensor_sha

@pytest.mark.parametrize('dtype',[torch.float32,torch.bfloat16])
def test_actual_rounded_repair_matches_scale_and_reduces_observed_interference(dtype):
    torch.manual_seed(542)
    p=torch.randn(32,64).to(dtype)
    c=(p.float()+.008*torch.randn(32,4)@torch.randn(4,64)).to(dtype)
    x=torch.randn(12,64).to(dtype)
    before=(tensor_sha(p),tensor_sha(c),tensor_sha(x))
    w,r=repair(p,c,x)
    assert r['status']=='CONSTRUCTED' and r['norm_match_relative_error']<=.05
    assert r['lower_observed_anchor_effect_than_scale'] and r['rounded_anchor_effect']<r['original_anchor_effect']
    assert r['training_steps']==0 and not r['admission'] and not r['general_retention_proven']
    assert before==(tensor_sha(p),tensor_sha(c),tensor_sha(x))
    assert all(v.data_ptr()!=p.data_ptr() for v in w.values())
    assert len({tensor_sha(v) for v in [p,c,*w.values()]})==4
    with pytest.raises(ContractError):repair(p,c,torch.zeros_like(x))

def test_refuse_mutation_wholly_inside_protected_span():
    p=torch.ones(8,16);c=p.clone();c[:,0]+=.01
    x=torch.zeros(1,16);x[0,0]=1
    w,r=repair(p,c,x)
    assert w=={} and r['status']=='REFUSED'
