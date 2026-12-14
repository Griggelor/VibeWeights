import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.native_target_tail_replay import TargetTailReplay,FrozenHeadFP32
from vibeweights.native_full_material import state_sha
from test_native_last_projection_replay_v08 import Model

def test_full_vocabulary_target_replay():
    torch.manual_seed(519);m=Model().eval().requires_grad_(False)
    before=state_sha(m);e=[dict(input_ids=torch.tensor([[1,2,3,4]]),target_ids=torch.tensor([5,6]))]
    c=TargetTailReplay(m,e)
    with pytest.raises(ContractError):c.fit_target('target-native',steps=1)
    r=c.qualify()
    assert len(r['cases'])==2
    for v in r['cases']:
        assert set(v['comparisons'])=={'target-native','target-fp32-backward'}
    for mode in r['qualified_modes']:
        assert all(v['comparisons'][mode]['gradient_exact'] for v in r['cases'])
        w,fit=c.fit_target(mode,steps=1)
        assert state_sha(m)==before and w.data_ptr()!=c.module.weight.data_ptr()
    # Test fail-closed even if a particular platform differs in GEMM rounding.
    c.rows[0]['residual'].add_(.1)
    for mode in r['qualified_modes']:
        with pytest.raises(ContractError):c.fit_target(mode,steps=1)

def test_fp32_head_backward_retains_native_forward():
    torch.manual_seed(519);x=torch.randn(1,3,8,requires_grad=True);w=torch.randn(16,8)
    y=FrozenHeadFP32.apply(x,w,None);z=torch.nn.functional.linear(x,w)
    assert torch.equal(y,z)
    a=torch.autograd.grad(y.sum(),x)[0];b=torch.autograd.grad(z.sum(),x)[0]
    assert torch.equal(a,b)


def test_zero_resolution_clock_does_not_change_qualification(monkeypatch):
    import vibeweights.native_target_tail_replay as replay
    torch.manual_seed(522);m=Model().eval().requires_grad_(False)
    e=[dict(input_ids=torch.tensor([[1,2,3,4]]),target_ids=torch.tensor([5,6]))]
    c=TargetTailReplay(m,e)
    monkeypatch.setattr(replay.time,'monotonic',lambda: 7.)
    r=c.qualify()
    assert all(v['native_seconds']==0 for v in r['cases'])
    for case in r['cases']:
        for mode,record in case['comparisons'].items():
            assert record['seconds']==0 and record['speedup'] is None
            assert (mode in r['qualified_modes'])==all(all(row['comparisons'][mode][k] for k in ('logits_exact','ce_exact','gradient_exact','finite')) for row in r['cases'])
