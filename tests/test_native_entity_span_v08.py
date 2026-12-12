import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.native_span_association import NativeSpanAssociation
from vibeweights.native_entity_span import NativeEntitySpanLocator,whole_span_scores,span_posterior

def test_localizer_detached_and_bounds():
    torch.manual_seed(327)
    a=NativeEntitySpanLocator(8,width=4,max_span=3)
    x=torch.randn(2,5,8,requires_grad=True)
    s,b=a(x)
    assert s.shape==(2,12) and b[0]==(0,1) and b[-1]==(2,5)
    assert len(set(b))==len(b)
    s.sum().backward()
    assert x.grad is None and all(p.grad is not None for p in a.parameters())
    c=NativeEntitySpanLocator(8,width=4,max_span=3,neighbors=False)
    c.load_state_dict(a.state_dict())
    assert sum(p.numel() for p in c.parameters())==sum(p.numel() for p in a.parameters())
    with pytest.raises(ContractError):a(torch.zeros(1,257,8))

def test_exact_whole_span_and_rejection():
    a=NativeSpanAssociation(8,3,width=4,max_span=3).eval().requires_grad_(False)
    x=torch.randn(1,5,8);s,b=a.windows(x)
    assert torch.equal(whole_span_scores(a,x,(1,4)),s[0,b.index((1,4))])
    assert span_posterior(torch.tensor([7.,1.,0.]),4.,3.).argmax().item()==0
    assert span_posterior(torch.tensor([7.,6.,0.]),4.,3.).argmax().item()==3
    assert span_posterior(torch.tensor([4.,0.,0.]),4.,3.).argmax().item()==3
    with pytest.raises(ContractError):whole_span_scores(a,x,(0,5))
    with pytest.raises(ContractError):span_posterior(torch.tensor([1.,2.]),0.,-1.)
