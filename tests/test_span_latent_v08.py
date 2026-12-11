import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.span_latent import SpanLatentExpert,collect_span

def test_masked_prefix_and_gradients():
    torch.manual_seed(299);e=SpanLatentExpert('head',8,width=4)
    with torch.no_grad():e.output.weight.normal_()
    p=torch.randn(2,5,8,requires_grad=True);t=torch.randn(2,8,requires_grad=True)
    mask=torch.tensor([[True,True,True,False,False],[True,True,True,False,False]])
    g,d,w=e.evaluate(p,t,mask);g2,d2,w2=e.evaluate(p[:,:3],t)
    assert torch.allclose(g,g2) and torch.allclose(d,d2)
    assert not torch.count_nonzero(w[:,3:])
    (g.square().mean()+d.square().mean()).backward()
    assert p.grad is None and t.grad is None and e.key.weight.grad is not None
    with pytest.raises(ContractError):e.evaluate(p,t,torch.zeros_like(mask))

def test_local_activation_and_transport_match():
    torch.manual_seed(8);a=SpanLatentExpert('a',8,width=4);b=SpanLatentExpert('b',8,width=4)
    with torch.no_grad():
        a.gate.weight.zero_();a.gate.bias.fill_(1)
        b.gate.weight.zero_();b.gate.bias.fill_(-1)
        a.output.weight.normal_()
    p=torch.randn(1,6,8);t=torch.randn(1,8)
    d,receipt=collect_span([b,a],p,t)
    assert receipt['active']==['a'] and receipt['steps']==1
    assert torch.allclose(d,a.evaluate(p,t)[1])
    assert torch.equal(d,collect_span([a,b],p,t)[0])
    assert d.norm()<=.25*t.norm()+1e-6
    with pytest.raises(ContractError):collect_span([a,a],p,t)
    with pytest.raises(ContractError):collect_span([a],p[:,:,:7],t)
