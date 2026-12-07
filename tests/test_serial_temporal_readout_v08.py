import torch
import pytest
from vibeweights.serial_temporal_readout import initial,logits,fit,SEEDS,STEPS,HEAD
from vibeweights.reachability_weights import N
from vibeweights.serial_variation_acquisition import _pin
from vibeweights.abi import ContractError

def test_temporal_readout_shared_cell_and_terminal_control():
    t=initial(SEEDS[0]);s=torch.zeros((2,STEPS,N));q=torch.zeros((2,N));q[:,0]=1.
    s[0,1:,0]=1.;s[1,2:,0]=1.
    assert logits(s,q,t).shape==(2,)
    y=logits(s,q,t,terminal=True)
    assert y[0]==y[1]
    assert set(t)==set(HEAD)

def test_initial_no_fit_and_teacher_bound():
    s=torch.zeros((48,STEPS,N));q=torch.zeros((48,N));q[:,0]=1.
    y=[0,1]*24
    t,m=fit(s,q,y,seed=SEEDS[0],mode="initial")
    assert m["steps"]==0 and m["initial_sha256"]==m["final_sha256"]==_pin(t)
    with pytest.raises(ContractError):fit(s,q,[0]*48,seed=SEEDS[0],mode="initial")

def test_actual_training_updates_head_not_input():
    # Synthetic test only, never actual research evidence.
    s=torch.zeros((48,STEPS,N));q=torch.zeros((48,N));q[:,0]=1.
    for i in range(48):s[i,1+(i%2):,0]=1.
    original=s.clone()
    t,m=fit(s,q,[0,1]*24,seed=SEEDS[0],mode="trained")
    assert m["steps"]==512 and m["final_sha256"]!=m["initial_sha256"]
    assert torch.equal(s,original) and all(torch.isfinite(v).all() for v in t.values())
