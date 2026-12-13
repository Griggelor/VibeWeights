import torch
import torch.nn.functional as F
import pytest
from vibeweights.native_semantic_offspring import construct
from vibeweights.abi import ContractError

def test_actual_native_graph_and_source_immutable():
    torch.manual_seed(483)
    m=torch.nn.Sequential(torch.nn.Linear(8,8),torch.nn.Tanh(),torch.nn.Linear(8,6)).eval().requires_grad_(False)
    x=torch.randn(12,8);y=torch.arange(12)%6
    base={k:v.clone() for k,v in m.state_dict().items()}
    loss=lambda:F.cross_entropy(m(x),y)
    candidate,r=construct(m[0],loss,steps=8)
    assert r['native_initial_ce']==r['native_zero_ce']
    assert r['native_hook_final_ce']<r['native_initial_ce']
    assert 0<r['realized_relative_frobenius']<=r['relative_cap']
    assert all(torch.equal(v,base[k]) for k,v in m.state_dict().items())
    assert candidate.data_ptr()!=m[0].weight.data_ptr()
    assert not r['admission'] and r['merged_native_evaluation_required']
    # The caller can construct a separate complete child; no source write.
    import copy
    child=copy.deepcopy(m)
    with torch.no_grad():child[0].weight.copy_(candidate)
    assert torch.equal(m[0].weight,base['0.weight'])
    assert not torch.equal(child[0].weight,m[0].weight)
def test_invalid_or_no_gradient_fails_closed():
    m=torch.nn.Linear(8,8).eval().requires_grad_(False)
    with pytest.raises(ContractError):construct(m,lambda:torch.tensor(float('nan')),steps=1)
    with pytest.raises(ContractError):construct(m,lambda:torch.tensor(1.),steps=25)
