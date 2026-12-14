import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_shared_zero_gradient import ZeroResidualReference
from vibeweights.native_full_material import state_sha
from test_native_last_projection_replay_v08 import Model

@pytest.mark.parametrize('dtype',[torch.float32,torch.bfloat16])
def test_shared_native_zero_gradient_multiple_actual_bases(dtype):
    torch.manual_seed(540)
    m=Model().to(dtype).eval().requires_grad_(False)
    before=state_sha(m)
    e=[dict(input_ids=torch.tensor([[1,2,3,4]]),target_ids=torch.tensor([5,6])),
       dict(input_ids=torch.tensor([[2,3,4,5,6,7]]),target_ids=torch.tensor([8,9,10])),
       dict(input_ids=torch.tensor([[4,5,6,7,8]]),target_ids=torch.tensor([9,10,11,12]))]
    cache=TargetTailReplay(m,e)
    def basis():
        a=torch.randn(4,cache.module.weight.shape[1]);return a/a.norm()
    ref=ZeroResidualReference(cache,basis())
    for i in range(2):
        receipt=ref.compare(basis())
        assert receipt['gradient_exact'] and receipt['ce_exact']
    assert len(ref.receipt()['verified_bases'])==3 and state_sha(m)==before
    assert not ref.receipt()['nonzero_reference_reusable']
    ref.rows[0]['grad'][0,0,0]+=1
    with pytest.raises(ContractError):ref.gradient(basis())
