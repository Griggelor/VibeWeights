import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.native_value_bank import NativeValueBank

def test_zero_identity_slot_gradient_and_abstention():
    a=NativeValueBank(8,4)
    h=torch.randn(1,5,8,requires_grad=True)
    p=torch.tensor([[0.,1.,0.,0.,0.]])
    d=a(p,h,first_position=2)
    assert torch.equal(h+d,h)
    d.sum().backward()
    assert h.grad is None
    assert torch.count_nonzero(a.values.grad[1])==8
    assert torch.count_nonzero(a.values.grad[[0,2,3]])==0
    with torch.no_grad():a.values.normal_()
    d=a(p,h,first_position=2)
    assert torch.count_nonzero(d[:,:2])==0
    assert torch.all(d.norm(dim=-1)<=.25*h.norm(dim=-1)+1e-6)
    assert not torch.count_nonzero(a(torch.tensor([[0.,0.,0.,0.,1.]]),h,first_position=2))
    with pytest.raises(ContractError):a(p*2,h,first_position=2)
    with pytest.raises(ContractError):a(p,h,first_position=5)

def test_posterior_mixture_and_value_swap():
    a=NativeValueBank(8,2,max_fraction=1.)
    h=torch.ones(1,3,8)
    with torch.no_grad():
        a.values[0].fill_(.1);a.values[1].fill_(-.1)
    p=torch.tensor([[.75,.25,0.]])
    assert torch.allclose(a(p,h,first_position=1)[:,1:],torch.full((1,2,8),.05))
    p=torch.tensor([[0.,1.,0.]])
    assert torch.allclose(a(p,h,first_position=1)[:,1:],torch.full((1,2,8),-.1))
