import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.adaptive_latent import AdaptiveLatentExpert,collect_latent
from vibeweights.latent_local_depth import LatentDepthHead
from vibeweights.latent_group_recurrence import recurrent_collect_latent

def make(owner,late=False):
    e=AdaptiveLatentExpert(owner,2,width=1,iterations=2,max_fraction=.25)
    with torch.no_grad():
        for p in e.parameters():p.zero_()
        e.input.bias.fill_(1.)
        e.state.bias_ih[2]=2.
        e.output.weight[1,0]=.2
        e.gate.bias.fill_(-.1 if late else 1.)
        if late:e.gate.weight[0,3]=2.
    return e

def test_actual_group_recurrence_changes_local_membership_and_bounds_total_work():
    es=[make('a'),make('b',True)];hs={e.id:LatentDepthHead(e) for e in es}
    x=torch.tensor([[1.,0.]]);trace=[];hooks=[e.state.register_forward_hook(lambda *_:trace.append(1)) for e in es]
    try:
        kwargs=dict(depth_heads=hs,max_private_steps=2,max_rounds=2,max_total_recurrent_steps=8)
        with pytest.raises(ContractError,match='preflight budget'):
            recurrent_collect_latent(es,x,x,**{**kwargs,'max_total_recurrent_steps':7})
        assert trace==[]
        y,r=recurrent_collect_latent(es,x,x,**kwargs)
        assert [v['receipt']['active'] for v in r['rounds']]==[['a'],['a','b']]
        assert r['actual_recurrent_steps']==len(trace)==3
        assert r['preflight_recurrent_steps']==8
        assert r['termination']=='round_budget' and r['token_generation_calls']==0
        assert (y-x).norm()<=.5*x.norm()+1e-6 and y[0,1]>0
        assert torch.equal(x,torch.tensor([[1.,0.]]))
        assert not r['release_authorized'] and not r['semantic_verification']
        y2,r2=recurrent_collect_latent(list(reversed(es)),x,x,**kwargs)
        assert torch.equal(y,y2) and r==r2
        assert all(h.revision==0 for h in hs.values())
    finally:
        for h in hooks:h.remove()

def test_group_stagnation_and_legacy_receipt_unchanged():
    e=make('a');x=torch.tensor([[1.,0.]])
    with torch.no_grad():e.output.weight.zero_()
    h=LatentDepthHead(e)
    y,r=recurrent_collect_latent([e],x,x,depth_heads={'a':h},max_private_steps=1,max_rounds=3,
        max_total_recurrent_steps=3)
    assert torch.equal(y,x) and r['termination']=='exact_state_stagnation'
    assert len(r['rounds'])==1 and r['actual_recurrent_steps']==1
    _,old=collect_latent([e],x,x)
    assert old==dict(active=['a'],steps=1,status='STAGNATION',faults=[])
