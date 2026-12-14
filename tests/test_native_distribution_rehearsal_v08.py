import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_distribution_rehearsal import Rehearsal,CHECKPOINTS
from vibeweights.native_full_material import state_sha
from test_native_last_projection_replay_v08 import Model

def test_full_vocabulary_rehearsal_is_native_and_private():
    torch.manual_seed(530);m=Model().eval().requires_grad_(False);before=state_sha(m)
    ex=[dict(input_ids=torch.tensor([[1,2,3,4,5,6]]),target_ids=torch.tensor([5,6,7,8,9]))]
    ae=[dict(input_ids=torch.tensor([[11,12,13]]),target_ids=torch.tensor([14,15]))]
    c=TargetTailReplay(m,ex);p=TargetTailReplay(m,ae);r=Rehearsal(c,p)
    with torch.no_grad():
        ce,kl,_=r.terms(True);assert abs(float(kl))<1e-6
    with pytest.raises(ContractError):r.fit()
    with pytest.raises(ContractError):Rehearsal(c,c)
    w,receipt=r.fit(permit_approximate_research=True)
    assert state_sha(m)==before and not receipt['admission']
    if w is not None:
        assert [x['step'] for x in receipt['trajectory']]==list(CHECKPOINTS)
        merged=r.merged_measurement(w)
        assert merged['state_sha256']!=before and state_sha(m)==before
    else:assert receipt['status']=='PROBE_REFUSED'
    r.reference[0][0,0]+=1
    with pytest.raises(ContractError):r.assert_live()
