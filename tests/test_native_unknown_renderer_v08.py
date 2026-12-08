import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.native_span_association import NativeSpanAssociation
from vibeweights.native_unknown_renderer import NativeDomainGate,NativeUnknownRenderer

def make():
    a=NativeSpanAssociation(8,3,width=4,max_span=2).eval().requires_grad_(False)
    g=NativeDomainGate(8,width=4)
    with torch.no_grad():
        a.values.normal_(0,.1)
        for p in g.parameters():p.zero_()
    g.eval().requires_grad_(False)
    return a,g,NativeUnknownRenderer(g)

def test_unknown_only_and_domain_exclusion():
    a,g,u=make();s=torch.randn(1,4,8);t=torch.randn(1,6,8)
    a.calibrate(32.,0.);g.calibrate(-1.)
    d,p,score,active=u(a,s,t,prompt_len=4)
    assert p.argmax().item()==3 and active.item() and not torch.count_nonzero(d)
    d.sum().backward()
    assert u.unknown_value.grad is not None and torch.count_nonzero(u.unknown_value.grad)
    assert all(p.grad is None for p in a.parameters())
    assert all(p.grad is None for p in g.parameters())
    with torch.no_grad():u.unknown_value.normal_()
    d,*_=u(a,s,t,prompt_len=4)
    assert not torch.count_nonzero(d[:,:3]) and torch.count_nonzero(d[:,3:])
    assert torch.all(d.norm(dim=-1)<=.25*t.norm(dim=-1)+1e-6)
    d,*_=u(a,s,t,prompt_len=4,enable_unknown=False)
    assert not torch.count_nonzero(d)
    g.calibrate(1.)
    d,*_=u(a,s,t,prompt_len=4)
    assert not torch.count_nonzero(d)

def test_known_parent_preserved_and_binding():
    a,g,u=make();s=torch.randn(1,4,8);t=torch.randn(1,6,8)
    a.calibrate(-32.,0.);g.calibrate(-1.)
    with torch.no_grad():u.unknown_value.fill_(10)
    p=a.scores(s).softmax(-1)
    assert p.argmax().item()<3
    expected=a.residual(p,t,first_position=3)
    d,*_=u(a,s,t,prompt_len=4)
    assert torch.equal(d,expected)
    with pytest.raises(ContractError):u(a,s,t,prompt_len=3)
    with pytest.raises(ContractError):NativeUnknownRenderer(g.requires_grad_(True))

def test_domain_learning_detaches_native_states():
    g=NativeDomainGate(8,width=4);x=torch.randn(2,5,8,requires_grad=True)
    g(x).sum().backward()
    assert x.grad is None and all(p.grad is not None for p in g.parameters())
