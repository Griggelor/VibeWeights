import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.adaptive_latent import AdaptiveLatentExpert,collect_latent

def make(name,active):
    e=AdaptiveLatentExpert(name,8,width=4)
    with torch.no_grad():
        e.gate.weight.zero_();e.gate.bias.fill_(1. if active else -1.)
        e.output.weight.fill_(.25)
    return e

def test_local_activation_and_order_independent_bounded_contributions():
    torch.manual_seed(298)
    a=make('a',True);b=make('b',True);c=make('c',False)
    x=torch.randn(1,8);y=torch.randn(1,8)
    d,receipt=collect_latent([c,b,a],x,y)
    assert receipt=={'active':['a','b'],'steps':2,'status':'STAGNATION','faults':[]}
    assert d.norm()<=.25*y.norm()+1e-6
    assert torch.equal(d,collect_latent([a,b,c],x,y)[0])
    assert not torch.equal(d,torch.zeros_like(d))
    z,r=collect_latent([c],x,y)
    assert r['active']==[] and r['steps']==0 and not torch.count_nonzero(z)

def test_local_recurrent_training_detaches_native_sources():
    torch.manual_seed(5)
    e=AdaptiveLatentExpert('head',8,width=4)
    x=torch.randn(6,8,requires_grad=True);y=torch.randn(6,8,requires_grad=True)
    opt=torch.optim.Adam(e.parameters(),lr=.02)
    target=torch.full_like(y,.025)
    before=(e.residual(x,y)-target).square().mean().item()
    for _ in range(20):
        opt.zero_grad()
        loss=(e.residual(x,y)-target).square().mean()+.01*e.relevance_logits(x,y).square().mean()
        loss.backward();opt.step()
    assert x.grad is None and y.grad is None
    assert (e.residual(x,y)-target).square().mean().item()<before

def test_invalid_shapes_duplicates_and_parameters():
    a=make('a',True);x=torch.ones(1,8)
    for experts,source,target in (([a,a],x,x),([a],x,torch.ones(1,9)),([a],x,torch.full_like(x,float('nan')))):
        with pytest.raises(ContractError):collect_latent(experts,source,target)
    with pytest.raises(ContractError):AdaptiveLatentExpert('bad',2049)
    with pytest.raises(ContractError):AdaptiveLatentExpert('bad',8,iterations=True)
