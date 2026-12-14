import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_approximate_trajectory import compare,approximate_probe_ok
from vibeweights.native_full_material import state_sha
from test_native_last_projection_replay_v08 import Model

def test_explicit_approximate_research_scope():
    torch.manual_seed(523);m=Model().eval().requires_grad_(False)
    before=state_sha(m)
    e=[dict(input_ids=torch.tensor([[1,2,3,4]]),target_ids=torch.tensor([5,6]))]
    cache=TargetTailReplay(m,e)
    with pytest.raises(ContractError):compare(cache)
    result=compare(cache,permit_approximate_research=True)
    assert state_sha(m)==before and not result['admission'] and not result['formal_qualification']
    if result['status']=='COMPLETED':
        assert result['training_steps']==8
        assert set(result['trajectories'])=={'target-native','target-fp32-backward'}
        assert result['rounded_candidate_difference_relative_exact_update']>=0
    else:
        assert result['status']=='PROBE_REFUSED' and result['training_steps']==0
    assert ('target-fp32-backward' in cache.qualified_modes)==result['approximate_mode_exact_qualified']

def test_approximate_probe_is_not_exact_qualification():
    row=dict(logits_exact=True,ce_exact=True,finite=True,gradient_exact=False,gradient_relative_l2=.01,gradient_cosine=.9999)
    r=dict(cases=[dict(mode=k,comparisons={'target-fp32-backward':dict(row)}) for k in ('zero','nonzero')])
    assert approximate_probe_ok(r)
    r['cases'][1]['comparisons']['target-fp32-backward']['gradient_relative_l2']=.03
    assert not approximate_probe_ok(r)
