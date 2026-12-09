import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.native_span_association import NativeSpanAssociation
from vibeweights.local_association_extension import LocalAssociationExtension
from vibeweights.native_unknown_renderer import NativeDomainGate,NativeUnknownRenderer
from vibeweights.native_boundary_verifier import NativeBoundaryVerifier,candidate_features,compose_verified_memory

def make():
    torch.manual_seed(324)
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
    e=LocalAssociationExtension(a,b).eval()
    v=NativeBoundaryVerifier(8,width=4)
    with torch.no_grad():
        for p in v.parameters():p.zero_()
    return a,b,g,u,e,v.eval().requires_grad_(False)

def test_veto_preserves_or_rejects_never_recruits():
    a,b,g,u,e,v=make();s=torch.randn(1,5,8);h=torch.randn(1,7,8)
    a.calibrate(-32.,0.);b.calibrate(32.,0.);v.calibrate(-1.)
    x,r,i,_=compose_verified_memory(e,u,s,h,prompt_len=5)
    y,r2,i2,_=compose_verified_memory(e,u,s,h,prompt_len=5,verifier=v)
    assert r.item()==1 and torch.equal(x,y) and torch.equal(i,i2)
    v.calibrate(1.)
    z,r3,i3,_=compose_verified_memory(e,u,s,h,prompt_len=5,verifier=v)
    assert r3.item()==0 and i3.item()==5
    assert not torch.count_nonzero(z[:,:4]) and torch.count_nonzero(z[:,4:])
    assert torch.all(z.norm(dim=-1)<=.25*h.norm(dim=-1)+1e-6)
    b.calibrate(-32.,0.)
    z,r3,*_=compose_verified_memory(e,u,s,h,prompt_len=5,verifier=v)
    assert r3.item()==3 and not torch.count_nonzero(z)
    b.calibrate(32.,0.);g.calibrate(1.)
    z,r3,*_=compose_verified_memory(e,u,s,h,prompt_len=5,verifier=v)
    assert r3.item()==1 and not torch.count_nonzero(z)

def test_candidate_features_and_matched_control():
    a,b,g,u,e,v=make();s=torch.randn(2,5,8,requires_grad=True)
    i,x,spans=candidate_features(a,s)
    assert x.shape==(2,40) and len(spans)==2
    assert torch.equal(i,a.scores(s)[:,:3].argmax(-1))
    assert not x.requires_grad
    c=NativeBoundaryVerifier(8,width=4,neighbors=False)
    m=NativeBoundaryVerifier(8,width=4,neighbors=True)
    m.load_state_dict(c.state_dict())
    changed=x.clone();changed[:,16:]+=3
    assert torch.equal(c(x),c(changed))
    m(x).sum().backward()
    assert s.grad is None and all(p.grad is None for p in a.parameters())
    assert sum(p.numel() for p in m.parameters())==sum(p.numel() for p in c.parameters())
    with pytest.raises(ContractError):candidate_features(a.train(),s)
