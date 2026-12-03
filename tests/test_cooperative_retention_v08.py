import pytest
from vibeweights.abi import ContractError
from vibeweights.cooperative_retention import compare_coalitions

def row(i,correct=True):
    a=1 if correct else -1
    return {"case":str(i),"payload_sha256":str(i),"expected":[1,-1,1],
            "receipt":{"verified":correct,"candidate":[a,-1,1],"released":[1,-1,1] if correct else None,
            "members":["parity","relation"],"contributions":{"relation":[a,0,0],"parity":[0,-1,1]},
            "without":{"relation":{"verified":False},"parity":{"verified":False}},
            "marginal":{"relation":1. if correct else -1.,"parity":1.},"updates":[]}}

def test_cooperative_retention_nonvacuous():
    old=[row(i,i!=3) for i in range(4)]
    assert compare_coalitions(old,old,minimum_joint=3)["status"]=="BOUNDED_COOPERATIVE_RETENTION_PASS"
    bad=[row(i,i!=0) for i in range(4)]
    r=compare_coalitions(old,bad,minimum_joint=3)
    assert r["status"]=="RETENTION_LOSS" and r["lost_verified"]==["0"] and r["gained_verified"]==["3"]
    fail=[row(i,False) for i in range(4)]
    assert compare_coalitions(fail,fail,minimum_joint=3)["status"]=="INSUFFICIENT_BASELINE"
    changed=[row(i) for i in range(4)];changed[0]["receipt"]["without"]["relation"]["verified"]=True
    with pytest.raises(ContractError,match="counterfactual"):compare_coalitions(old,changed,minimum_joint=3)
