import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.native_association import NativeAssociation

def test_local_recognition_and_residual_contract():
    torch.manual_seed(315);a=NativeAssociation(16,3,width=8)
    s=torch.randn(2,7,16,requires_grad=True);t=torch.randn_like(s)
    scores=a.scores(s);scores.sum().backward()
    assert s.grad is None and a.keys.grad is not None
    with torch.no_grad():a.values.normal_()
    p=torch.tensor([[.8,.1,.05,.05],[.05,.05,.1,.8]])
    d=a.residual(p,t,first_position=4)
    assert not torch.count_nonzero(d[:,:4]) and not torch.count_nonzero(d[1])
    assert torch.count_nonzero(d[0,4:]) and torch.all(d.norm(dim=-1)<=.25*t.norm(dim=-1)+1e-6)
    with pytest.raises(ContractError):a.residual(p*2,t,first_position=4)
    with pytest.raises(ContractError):a.scores(s[:,:,:3])
    a.freeze_keys()
    assert a.values.requires_grad and not a.keys.requires_grad

def test_same_prefix_different_weight_content():
    a=NativeAssociation(8,2,width=4);b=NativeAssociation(8,2,width=4)
    b.load_state_dict(a.state_dict())
    with torch.no_grad():a.values[0,0]=1;b.values[0,0]=-1
    s=torch.randn(1,4,8);p=torch.tensor([[1.,0.,0.]])
    assert torch.equal(a.scores(s),b.scores(s))
    assert torch.equal(a.residual(p,s,first_position=3),-b.residual(p,s,first_position=3))
