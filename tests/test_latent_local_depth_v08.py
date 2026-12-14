import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.adaptive_latent import AdaptiveLatentExpert
from vibeweights.latent_local_depth import LatentDepthHead,core_pin

def expert():
    e=AdaptiveLatentExpert('a',1,width=1,iterations=2,max_fraction=1.)
    with torch.no_grad():
        for p in e.parameters():p.zero_()
        e.input.bias.fill_(1.)
        e.state.bias_ih[2]=2.
        e.output.weight.fill_(1.)
    return e

def test_actual_token_free_gru_adaptive_depth_and_shadow_isolation():
    e=expert();head=LatentDepthHead(e);original=core_pin(e);x=torch.ones(1,1);calls=[]
    hook=e.state.register_forward_hook(lambda *_:calls.append('gru'))
    try:
        def verify(v):
            assert len(calls)==2
            ok=float(v.item())>=1.65
            return ok,1. if ok else 0.
        d,r=e.adaptive_residual(x,x,head,max_steps=3,diagnostic=True,oracle=verify,learn=True)
        assert r['actual_recurrent_steps']==1 and r['diagnostic_shadow_steps']==1
        assert r['termination']=='local_stop' and r['evidence'][0]['target']==1.
        assert float(d.item())<.65 and head.revision==1
        before=head.sha256
        calls.clear()
        d,r=e.adaptive_residual(x,x,head,max_steps=3)
        assert r['actual_recurrent_steps']>=2 and r['diagnostic_shadow_steps']==0
        assert len(calls)==r['total_recurrent_steps'] and float(d.item())>=.65
        assert r['token_generation_calls']==0 and r['update'] is None and head.sha256==before
        assert core_pin(e)==original
        assert torch.allclose(e.residual(x,x),torch.tensor([[.7230207]]),atol=1e-6)
    finally:hook.remove()

def test_bad_feedback_no_update_and_negative_continue_credit():
    e=expert();h=LatentDepthHead(e);x=torch.ones(1,1);old=h.sha256
    with pytest.raises(ContractError,match='bounded independent'):
        e.adaptive_residual(x,x,h,max_steps=3,diagnostic=True,oracle=lambda _: (True,2.),learn=True)
    assert h.sha256==old
    def verify(v):
        ok=1.4<=float(v.item())<=1.6
        return ok,1. if ok else -1.
    d,r=e.adaptive_residual(x,x,h,max_steps=3,diagnostic=True,oracle=verify,learn=True)
    assert r['evidence'][0]['target']==-1. and h.revision==1
    _,r=e.adaptive_residual(x,x,h,max_steps=3)
    assert r['actual_recurrent_steps']==1 and r['total_recurrent_steps']==1
    with torch.no_grad():e.output.weight.add_(1.)
    with pytest.raises(ContractError,match='exact local latent depth head'):
        e.adaptive_residual(x,x,h,max_steps=3)
