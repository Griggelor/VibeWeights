import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.span_latent import SpanLatentExpert,LocalUtilityGate,UtilitySpanExpert,collect_span

def test_independent_gate_can_suppress_or_recruit_frozen_expert():
    e=SpanLatentExpert('head',8,width=4).requires_grad_(False)
    with torch.no_grad():e.output.weight.normal_();e.gate.bias.fill_(100)
    g=LocalUtilityGate(8,width=4)
    with torch.no_grad():
        for p in g.parameters():p.zero_()
        g.readout[-1].bias.fill_(-1.)
    wrapper=UtilitySpanExpert(e,g)
    prefix=torch.randn(1,5,8);target=torch.randn(1,8)
    d,receipt=collect_span([wrapper],prefix,target)
    assert receipt['active']==[] and not torch.count_nonzero(d)
    with torch.no_grad():g.readout[-1].bias.fill_(1.)
    d,receipt=collect_span([wrapper],prefix,target)
    assert receipt['active']==['head'] and torch.allclose(d,e.evaluate(prefix,target)[1])
    assert e.gate.bias.item()==100
    with pytest.raises(ContractError):UtilitySpanExpert(e,LocalUtilityGate(9))
    with pytest.raises(ContractError):UtilitySpanExpert(SpanLatentExpert('other',8),g)

def test_mask_and_detached_inputs():
    torch.manual_seed(305);g=LocalUtilityGate(8,width=4)
    p=torch.randn(2,6,8,requires_grad=True);t=torch.randn(2,8,requires_grad=True)
    mask=torch.tensor([[True,True,True,False,False,False]]*2)
    a=g(p,t,mask);b=g(p[:,:3],t)
    assert torch.allclose(a,b)
    a.sum().backward()
    assert p.grad is None and t.grad is None and g.key.weight.grad is not None
    with pytest.raises(ContractError):g(p,t,torch.zeros_like(mask))
