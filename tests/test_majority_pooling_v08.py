import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.graph_acquired_competence import features,pooled_features,POOLINGS,fit
from vibeweights.reachability_weights import N
from vibeweights.majority_pooling_experiment import PLAN,HELD_PLAN


def test_generic_mean_pooling_scale_and_fixed_legacy():
    state=torch.zeros(2,N);x=torch.zeros(2,180)
    state[0,:4]=1;state[1,:6]=1;x[0,-N:-N+8]=1;x[1,-N:]=1
    old=features(state,x)
    assert torch.equal(pooled_features(state,x,pooling=POOLINGS[0]),old)
    assert torch.allclose(pooled_features(state,x,pooling=POOLINGS[1]),torch.tensor([[.5,1.],[.5,1.]]))
    assert torch.allclose(pooled_features(state,x,pooling=POOLINGS[2])[:,0],torch.tensor([.5,.5]))
    with pytest.raises(ContractError):pooled_features(state,torch.zeros_like(x),pooling=POOLINGS[1])
    with pytest.raises(ContractError):pooled_features(state,x,pooling="unknown")


def test_matched_allocation_and_no_unseen_size_in_training():
    assert sum(2*g for s,n,g in PLAN if s=="practice")==48
    assert sum(2*g for s,n,g in HELD_PLAN)==144
    assert {n for s,n,g in PLAN if s=="practice"}.isdisjoint({n for s,n,g in PLAN if s=="size_ood"})
