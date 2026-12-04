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


def test_ideal_count_boundary_diagnostic_all_seeds():
    # This is deliberately not graph inference; it tests only the supplied
    # representation and unchanged learned readout optimizer.
    from vibeweights.graph_acquired_competence import SEEDS
    import torch.nn.functional as F
    def inputs(sizes,repeat):
        pairs=[(n,n//2+d,d) for n in sizes for d in (0,1) for _ in range(repeat)]
        state=torch.zeros(len(pairs),N);x=torch.zeros(len(pairs),180)
        for i,(n,k,y) in enumerate(pairs):
            state[i,:k]=1
            x[i,180-N:180-N+n]=1
        return state,x,[y for n,k,y in pairs]
    st,x,y=inputs((8,10,11),8)
    hs,hx,expected=inputs((9,12),1)
    assert expected==[0,1,0,1]
    for pooling in POOLINGS:
        for seed in SEEDS:
            t,_=fit(pooled_features(st,x,pooling=pooling),y,seed=seed,mode="trained")
            pred=(F.linear(pooled_features(hs,hx,pooling=pooling),t["majority.w"],t["majority.b"]).flatten()>0).int().tolist()
            # This diagnostic pins the current optimizer result, not a
            # scientific acceptance threshold or a learned graph state.
            assert pred==([0,1,1,1] if pooling==POOLINGS[0] else expected)
