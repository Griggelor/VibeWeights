import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.native_span_association import NativeSpanAssociation
from vibeweights.local_association_extension import LocalAssociationExtension
from vibeweights.native_unknown_renderer import NativeDomainGate, NativeUnknownRenderer
from vibeweights.native_entity_span import NativeEntitySpanLocator, whole_span_scores, span_posterior
from vibeweights.located_memory import compose_located_memory


def material(old_accept, new_accept, relevant):
    def bank(accept, value):
        b = NativeSpanAssociation(4, 2, width=2)
        with torch.no_grad():
            b.project.weight.zero_()
            b.bias.copy_(torch.tensor([2., -2.]))
            b.values.fill_(value)
        b.calibrate(-4. if accept else 32., 0.)
        return b.eval().requires_grad_(False)
    e = LocalAssociationExtension(bank(old_accept, 1.), bank(new_accept, -1.)).eval()
    gate = NativeDomainGate(4, width=2)
    with torch.no_grad():
        for p in gate.parameters():
            p.zero_()
        gate.network[-1].bias.fill_(1. if relevant else -1.)
    gate.eval().requires_grad_(False)
    u = NativeUnknownRenderer(gate)
    with torch.no_grad():
        u.unknown_value.fill_(.5)
    u.eval().requires_grad_(False)
    l = NativeEntitySpanLocator(4, width=2)
    with torch.no_grad():
        for p in l.parameters():
            p.zero_()
    return e, u, l.eval().requires_grad_(False)


@pytest.mark.parametrize('old,new,expected,slot', [(True,False,1,0),(False,True,2,2),(False,False,0,4),(True,True,3,4)])
def test_routes_and_exact_value(old, new, expected, slot):
    e,u,l = material(old,new,True)
    src = torch.ones(1,3,4)
    tgt = torch.ones(1,5,4)
    d,r,s,v,span = compose_located_memory(e,u,l,src,tgt,prompt_len=3)
    assert (int(r[0]),int(s[0]),bool(v[0]),span)==(expected,slot,True,(0,1))
    assert torch.equal(d[:,:2],torch.zeros_like(d[:,:2]))
    if expected in (1,2):
        b = e.parent if expected==1 else e.addition
        p = span_posterior(whole_span_scores(b,src,span),float(b.threshold),float(b.margin))[None,:]
        assert torch.equal(d,b.residual(p,tgt,first_position=2))
    elif expected==3:
        assert torch.count_nonzero(d)==0
    else:
        assert torch.all(d[:,2:]>0)
    assert torch.all(d.norm(dim=-1)<=tgt.norm(dim=-1)*e.max_fraction+1e-6)


def test_irrelevant_never_localizes_and_binding_fails_closed():
    e,u,l = material(True,True,False)
    s=torch.ones(1,3,4);t=torch.ones(1,5,4)
    def forbidden(*args):
        raise AssertionError('locator called on irrelevant query')
    handle=l.register_forward_pre_hook(forbidden)
    try:
        d,r,k,v,span=compose_located_memory(e,u,l,s,t,prompt_len=3)
        assert not bool(v[0]) and span is None and int(r[0])==0 and int(k[0])==4
        assert torch.equal(d,torch.zeros_like(t))
    finally:
        handle.remove()
    with pytest.raises(ContractError):
        compose_located_memory(e,u,l,s,t,prompt_len=2)
    with pytest.raises(ContractError):
        compose_located_memory(e,u,l,s.expand(2,-1,-1),t.expand(2,-1,-1),prompt_len=3)
    l.train()
    with pytest.raises(ContractError):
        compose_located_memory(e,u,l,s,t,prompt_len=3)
