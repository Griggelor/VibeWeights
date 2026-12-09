import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.native_span_association import NativeSpanAssociation
from vibeweights.local_association_extension import LocalAssociationExtension
from vibeweights.native_unknown_renderer import NativeDomainGate,NativeUnknownRenderer
from vibeweights.contextual_memory_renderer import ContextualValueRenderer,compose_memory

def make():
    torch.manual_seed(323)
    a=NativeSpanAssociation(8,3,width=4,max_span=2).eval().requires_grad_(False)
    b=NativeSpanAssociation(8,2,width=4,max_span=2).eval().requires_grad_(False)
    g=NativeDomainGate(8,width=4)
    with torch.no_grad():
        a.values.normal_(0,.1);b.values.normal_(0,.1)
        for p in g.parameters():p.zero_()
    g.eval().requires_grad_(False);g.calibrate(-1.)
    u=NativeUnknownRenderer(g)
    with torch.no_grad():u.unknown_value.normal_(0,.1)
    u.eval().requires_grad_(False)
    return a,b,g,u,LocalAssociationExtension(a,b).eval(),ContextualValueRenderer(8,width=4)

def test_frozen_composition_and_local_exclusion():
    a,b,g,u,e,render=make();s=torch.randn(1,5,8);h=torch.randn(1,7,8)
    a.calibrate(-32.,0.);b.calibrate(32.,0.)
    old,r,i,active=compose_memory(e,u,s,h,prompt_len=5)
    assert r.item()==1 and active.item()
    assert torch.equal(old,e.residual(s,h,first_position=4)[0])
    d,*_=compose_memory(e,u,s,h,prompt_len=5,renderer=render)
    assert torch.allclose(d,old,atol=1e-7,rtol=1e-6)
    d.sum().backward()
    assert render.out.weight.grad is not None and torch.count_nonzero(render.out.weight.grad)
    assert all(p.grad is None for p in e.parameters()) and all(p.grad is None for p in u.parameters())
    with torch.no_grad():render.out.weight.normal_(0,.1)
    a.calibrate(32.,0.)
    x,r,*_=compose_memory(e,u,s,h,prompt_len=5)
    y,*_=compose_memory(e,u,s,h,prompt_len=5,renderer=render)
    assert r.item()==0 and torch.equal(x,y) and torch.count_nonzero(y[:,4:])
    a.calibrate(-32.,0.);b.calibrate(-32.,0.)
    d,r,*_=compose_memory(e,u,s,h,prompt_len=5,renderer=render)
    assert r.item()==3 and not torch.count_nonzero(d)
    g.calibrate(1.)
    d,*_=compose_memory(e,u,s,h,prompt_len=5,renderer=render)
    assert not torch.count_nonzero(d)

def test_contextual_and_content_only_matched_shape():
    a,b,g,u,e,m=make();s=torch.randn(1,5,8);h=torch.randn(1,7,8)
    a.calibrate(-32.,0.);b.calibrate(32.,0.)
    m2=ContextualValueRenderer(8,width=4,contextual=False)
    m2.load_state_dict(m.state_dict())
    with torch.no_grad():m.out.weight.normal_(0,.1);m2.load_state_dict(m.state_dict())
    d,*_=compose_memory(e,u,s,h,prompt_len=5,renderer=m)
    assert not torch.count_nonzero(d[:,:4])
    assert torch.all(d.norm(dim=-1)<=.25*h.norm(dim=-1)+1e-6)
    assert sum(p.numel() for p in m.parameters())==sum(p.numel() for p in m2.parameters())
    with pytest.raises(ContractError):compose_memory(e.train(),u,s,h,prompt_len=5,renderer=m)
