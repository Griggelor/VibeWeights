import pytest
from vibeweights.abi import ContractError
from vibeweights.retention_gate import paired_retention

def test_paired_retention_not_vacuous_or_net_gain_only():
    y=[0,1,0,1]
    assert paired_retention(y,[1,-1,1,-1],[1,-1,1,-1],minimum_correct=3)["status"]=="INSUFFICIENT_BASELINE"
    r=paired_retention(y,[-1,1,-1,-1],[1,1,-1,1],minimum_correct=3)
    assert r["status"]=="RETENTION_LOSS" and r["lost_indices"]==[0] and r["gained_indices"]==[3]
    assert paired_retention(y,[-1,1,-1,-1],[-1,1,-1,1],minimum_correct=3)["status"]=="BOUNDED_RETENTION_PASS"
    with pytest.raises(ContractError):paired_retention(y,[1,1,1,1],[1,1,1,float("nan")],minimum_correct=3)
    with pytest.raises(ContractError):paired_retention(y,[1,1,1,1],[1,1,1,1],minimum_correct=2)
