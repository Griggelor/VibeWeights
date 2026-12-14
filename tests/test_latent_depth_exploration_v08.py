import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.latent_local_depth import LatentDepthHead,core_pin
from test_latent_local_depth_v08 import expert

def test_bounded_exploration_reaches_previously_unobserved_native_state():
    e=expert();x=torch.ones(1,1);ordinary=LatentDepthHead(e);explore=LatentDepthHead(e)
    core=core_pin(e);calls=[];hook=e.state.register_forward_hook(lambda *_:calls.append(1))
    try:
        def oracle(value):
            ok=float(value.item())>1.8
            return ok,float(ok)
        _,r=e.adaptive_residual(x,x,ordinary,max_steps=3,diagnostic=True,oracle=oracle,learn=True)
        assert len(calls)==2 and r['actual_recurrent_steps']==1 and ordinary.revision==0
        assert r['evidence'][0]['target'] is None and 'exploration' not in r
        calls.clear()
        def verify(value):
            assert len(calls)==3
            return oracle(value)
        d,q=e.adaptive_residual(x,x,explore,max_steps=3,diagnostic=True,oracle=verify,learn=True,explore_steps=3)
        assert q['actual_recurrent_steps']==3 and q['diagnostic_shadow_steps']==0
        assert q['exploration']['forced_continuations']==2
        assert all(not row['policy_continue'] and row['exploration_forced'] for row in q['trace'])
        assert [v['target'] for v in q['evidence']]==[None,1.]
        assert explore.revision==1 and q['update']['observations']==1 and float(d.item())>.8
        assert core_pin(e)==core
        calls.clear();prior=explore.sha256
        with pytest.raises(ContractError,match='explicit latent depth diagnostic'):
            e.adaptive_residual(x,x,explore,max_steps=3,explore_steps=2)
        assert calls==[] and explore.sha256==prior
        _,held=e.adaptive_residual(x,x,explore,max_steps=3)
        assert 'exploration' not in held and held['update'] is None and explore.sha256==prior
        assert held['diagnostic_shadow_steps']==0
    finally:hook.remove()
