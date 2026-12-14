import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.latent_global_reflection import ReflectionHead
from vibeweights.latent_intergroup import run
from test_latent_group_recurrence_v08 import make
from test_latent_intergroup_v08 import group

def test_local_reflection_learns_to_enable_real_cross_group_wave():
    a=make('a');b=make('b',True)
    with torch.no_grad():b.gate.weight.zero_();b.gate.weight[0,1]=2.
    ga,gb=group('ga',a),group('gb',b)
    heads={'ga':{'a':ReflectionHead('ga',a)},'gb':{'b':ReflectionHead('gb',b)}}
    calls=[];hooks=[e.state.register_forward_hook(lambda *_:calls.append(1)) for e in (a,b)]
    try:
        def oracle(states):
            assert len(calls)==3
            ok=float(states['gb'][0,1])>0.
            return ok,float(ok)
        kw=dict(session='s',episode='e',offers=[('ga','gb')],requests=[('ga','gb')],waves=2,
            max_private_steps=1,max_group_rounds=1,max_total_steps=4,reflection_heads=heads)
        y,r=run([ga,gb],**kw,reflection_diagnostic=True,reflection_oracle=oracle,learn_reflection=True)
        f=r['global_reflection']
        assert len(r['waves'])==1 and f['termination']=='all_local_reflection_stop'
        assert r['waves'][0]['delivery_mode']=='diagnostic_shadow'
        assert torch.equal(y['gb'],gb.target) and f['shadow_recurrent_steps']==2
        assert f['applied_recurrent_steps']==1 and f['evidence'][0]['pivotal_owners']==[['ga','a']]
        assert f['evidence'][0]['target']==1. and heads['ga']['a'].revision==1
        assert heads['gb']['b'].revision==0
        calls.clear();prior=heads['ga']['a'].sha256
        z,t=run([ga,gb],**kw)
        assert len(t['waves'])==2 and t['waves'][0]['delivery_mode']=='actual'
        assert float(z['gb'][0,1])>0. and t['global_reflection']['shadow_wave'] is None
        assert heads['ga']['a'].sha256==prior and len(calls)==3
        assert t['token_generation_calls']==0 and not t['release_authorized']
        with pytest.raises(ContractError,match='scoped local reflection'):
            run([ga,gb],**{**kw,'reflection_heads':{'ga':{'a':ReflectionHead('other',a)},'gb':heads['gb']}})
    finally:
        for h in hooks:h.remove()
