import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_prompt_basis import PromptBasis
from vibeweights.native_full_material import state_sha
from test_native_last_projection_replay_v08 import Model

def test_actual_answer_free_prompt_basis_and_rounded_effect():
    torch.manual_seed(534);m=Model().eval().requires_grad_(False);before=state_sha(m)
    e=[dict(input_ids=torch.tensor([[i,i+1,14,15]]),target_ids=torch.tensor([14,15,12])) for i in range(1,7)]
    cache=TargetTailReplay(m,e)
    neg=[torch.tensor([[8,9]]),torch.tensor([[9,10]])]
    p=PromptBasis(cache,neg)
    assert all(x.shape[1]==2 for x in p.positive_ids)
    a,ra=p.direction('prompt-first');c,rc=p.direction('prompt-contrastive')
    assert a.shape==c.shape and rc['negative_normalized_effect']<=1e-6
    assert rc['cohort_sha256']==ra['cohort_sha256']
    w=cache.module.weight.detach()+torch.randn(cache.module.weight.shape[0],4)@c*.01
    assert p.rounded_effect(w)['negative_to_positive_effect']<1e-4
    assert state_sha(m)==before
    with pytest.raises(ContractError):PromptBasis(cache,[p.positive_ids[0]])
    p.negative[0,0]+=1
    with pytest.raises(ContractError):p.direction('prompt-first')
