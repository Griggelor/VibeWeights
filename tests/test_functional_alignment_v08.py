import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.functional_alignment import functional_alignment

def test_gradients_reference_detached_and_frozen_suffix():
    torch.manual_seed(303)
    adapter=torch.nn.Linear(8,8,bias=False)
    suffix=torch.nn.Linear(8,12,bias=False).requires_grad_(False)
    x=torch.randn(1,3,8);target=torch.randn_like(x,requires_grad=True)
    reference=torch.randn(12,requires_grad=True)
    opt=torch.optim.Adam(adapter.parameters(),lr=.02)
    def loss():
        d=adapter(x)
        return functional_alignment(reference,suffix(d[0,-1]),d,target)[0]
    before=float(loss().detach())
    for _ in range(25):
        opt.zero_grad();loss().backward();opt.step()
    assert float(loss().detach())<before
    assert reference.grad is None and target.grad is None and suffix.weight.grad is None
    assert adapter.weight.grad is not None

def test_functional_alignment_shapes_and_equal_reference():
    r=torch.randn(10);d=torch.randn(1,3,8)
    l,k,s=functional_alignment(r,r,d,d)
    assert l.abs()<1e-6 and k.abs()<1e-6 and s==0
    with pytest.raises(ContractError):functional_alignment(r,r[:-1],d,d)
    with pytest.raises(ContractError):functional_alignment(r,r,d,d,structural_weight=float('nan'))
