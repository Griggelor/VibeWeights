import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.native_span_association import NativeSpanAssociation
from vibeweights.native_value_correction import NativeValueCorrection,first_token_competition

def test_frozen_parent_and_unknown_parity():
    torch.manual_seed(321)
    a=NativeSpanAssociation(8,3,width=4,max_span=2).eval().requires_grad_(False)
    with torch.no_grad():a.values.normal_(0,.1)
    parent={k:v.clone() for k,v in a.state_dict().items()}
    b=NativeValueCorrection(a);h=torch.randn(2,6,8)
    p=torch.tensor([[.9,.05,.02,.03],[0.,0.,0.,1.]])
    assert torch.equal(b.residual(p,h,first_position=3),a.residual(p,h,first_position=3))
    opt=torch.optim.AdamW([b.correction],lr=.01,weight_decay=.1)
    for _ in range(5):
        opt.zero_grad(set_to_none=True)
        loss=b.residual(p,h,first_position=3).sum()
        loss.backward();opt.step()
    assert torch.count_nonzero(b.correction)>0
    assert all(torch.equal(a.state_dict()[k],v) for k,v in parent.items())
    d=b.residual(p,h,first_position=3)
    assert not torch.count_nonzero(d[1]) and not torch.count_nonzero(d[:,:3])
    assert torch.all(d.norm(dim=-1)<=.25*h.norm(dim=-1)+1e-6)
    assert all(p.grad is None for p in a.parameters())
    assert torch.equal(b.scores(h),a.scores(h))
    with pytest.raises(ContractError):NativeValueCorrection(a.requires_grad_(True))

def test_competition_gradient_and_bounds():
    x=torch.tensor([0.,1.,2.,3.],requires_grad=True)
    loss=first_token_competition(x,1,(2,3))
    loss.backward()
    assert x.grad[1]<0 and x.grad[2]>0 and x.grad[3]>0 and x.grad[0]==0
    assert first_token_competition(x.detach()+9,1,(2,3))==loss.detach()
    with pytest.raises(ContractError):first_token_competition(x,1,(1,))
    with pytest.raises(ContractError):first_token_competition(x,1,(2,2))
