import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.native_protected_basis import protected_basis,rounded_leakage
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_full_material import state_sha
from test_native_last_projection_replay_v08 import Model

def test_protected_basis_uses_actual_distinct_training_paths():
    torch.manual_seed(527);m=Model().eval().requires_grad_(False)
    before=state_sha(m)
    e=[dict(input_ids=torch.tensor([[1,2,3,4,5,6]]),target_ids=torch.tensor([5,6,7,8,9]))]
    p=[dict(input_ids=torch.tensor([[11,12]]),target_ids=torch.tensor([13]))]
    c=TargetTailReplay(m,e);a=TargetTailReplay(m,p)
    v,r=protected_basis(c,a)
    assert v.shape==(4,c.module.weight.shape[1])
    assert r['unrounded_relative_activation_leakage']<=1e-6
    w=c.module.weight.detach()
    changed=w+torch.randn(w.shape[0],4)@v*.01
    q=rounded_leakage(c,a,changed)
    assert q['descriptive_low_leakage'] and state_sha(m)==before
    with pytest.raises(ContractError):protected_basis(c,c)
