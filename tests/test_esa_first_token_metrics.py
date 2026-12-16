import pytest
import torch
from vibeweights.esa_first_token_metrics import metrics

def test_full_vocabulary_rank_and_ties():
    x=torch.tensor([4.,1.,3.,3.,-1.],dtype=torch.bfloat16)
    m=metrics(x,[1,2,4],1)
    assert m["candidate_correct_margin"]==2
    assert (m["expected_token_rank_min"],m["expected_token_rank_max"])==(2,3)
    assert m["global_top_id"]==0 and m["candidate_best_id"]==2
    assert m["top_minus_expected"]==1
    assert metrics(x,[1],0)["candidate_correct_margin"] is None
    with pytest.raises(ValueError):metrics(x,[2,2],0)
    with pytest.raises(ValueError):metrics(x,[1],1)
