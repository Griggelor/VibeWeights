import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.native_span_association import NativeSpanAssociation

def test_windows_and_local_training():
    torch.manual_seed(316);a=NativeSpanAssociation(8,3,width=4,max_span=3)
    x=torch.randn(1,6,8,requires_grad=True)
    s,b=a.windows(x)
    assert s.shape==(1,15,3) and b[0]==(0,1) and b[-1]==(3,6)
    loss=a.practice_loss(x,1,(2,4))+a.practice_loss(x,3)
    loss.backward()
    assert x.grad is None and a.keys.grad is not None and a.project.weight.grad is not None
    with pytest.raises(ContractError):a.practice_loss(x,1,(0,5))
    with pytest.raises(ContractError):a.practice_loss(x,3,(0,1))

def test_calibrated_rejection_and_value_transport():
    a=NativeSpanAssociation(8,3,width=4);x=torch.randn(1,7,8)
    a.calibrate(32.,0.)
    with torch.no_grad():a.values.normal_()
    p=a.scores(x).softmax(-1)
    assert p.argmax(-1).item()==3
    assert not torch.count_nonzero(a.residual(p,x,first_position=5))
    a.calibrate(-32.,0.)
    p=a.scores(x).softmax(-1)
    # Strict margin may reject an exact tie; either way transport bounded.
    d=a.residual(p,x,first_position=5)
    assert not torch.count_nonzero(d[:,:5])
    assert torch.all(d.norm(dim=-1)<=.25*x.norm(dim=-1)+1e-6)
    a.freeze_keys()
    assert a.values.requires_grad and not a.project.weight.requires_grad
    with pytest.raises(ContractError):a.calibrate(0.,-1.)
