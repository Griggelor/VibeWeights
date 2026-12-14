import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.latent_local_depth import LatentDepthHead
from vibeweights.latent_group_depth import GroupDepthHead,decide,finish
from vibeweights.latent_group_recurrence import recurrent_collect_latent
from test_latent_group_recurrence_v08 import make

def test_local_group_depth_learns_from_unapplied_real_round():
    es=[make('a')];x=torch.tensor([[1.,0.]])
    hs={e.id:LatentDepthHead(e) for e in es}
    gs={e.id:GroupDepthHead(e) for e in es}
    calls=[];hook=es[0].state.register_forward_hook(lambda *_:calls.append(1))
    try:
        def verify(v):
            assert len(calls)==2
            ok=float(v[0,1])>.15
            return ok,1. if ok else 0.
        kw=dict(depth_heads=hs,group_heads=gs,max_private_steps=1,max_rounds=2,max_total_recurrent_steps=2)
        y,r=recurrent_collect_latent(es,x,x,**kw,diagnostic=True,oracle=verify,learn=True)
        assert r['termination']=='all_local_group_stop'
        assert len(r['rounds'])==1 and r['actual_recurrent_steps']==2
        g=r['group_depth']
        assert g['shadow_recurrent_steps']==1 and g['applied_recurrent_steps']==1
        assert float(y[0,1])<.15 and g['evidence'][0]['target']==1.
        assert g['evidence'][0]['pivotal_owners']==['a'] and gs['a'].revision==1
        assert hs['a'].revision==0
        calls.clear();old=gs['a'].sha256
        y,r=recurrent_collect_latent(es,x,x,**kw)
        assert len(r['rounds'])==2 and float(y[0,1])>.15
        assert r['group_depth']['shadow_recurrent_steps']==0
        assert gs['a'].sha256==old and len(calls)==2
        assert r['token_generation_calls']==0 and not r['release_authorized']
    finally:hook.remove()

def test_redundant_requests_do_not_receive_causal_credit():
    es=[make('a'),make('b')];x=torch.tensor([[1.,0.]])
    gs={e.id:GroupDepthHead(e) for e in es}
    for h in gs.values():
        h.weights[-1]=1.;h.sha256=h.identity()
    pins={k:h.sha256 for k,h in gs.items()}
    req,local=decide(gs,['a','b'],x,x,x,1,2)
    assert req['requesters']==['a','b']
    result=finish(es,gs,pins,[(req,local,x,x+1.,True)],lambda v:(bool(v[0,0]>1),float(v[0,0]>1)),True)
    assert result['evidence'][0]['target']==1. and result['evidence'][0]['pivotal_owners']==[]
    assert result['updates']==[] and all(h.revision==0 for h in gs.values())
