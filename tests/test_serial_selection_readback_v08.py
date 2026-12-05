import sqlite3
import pytest
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_serial import FOUR_POLICY,METRICS,BUDGET
from vibeweights.serial_selection_readback import _check_attempts,_head_pin,read_serial_selection_evidence
from vibeweights.coalition import Cooperation


def fixture():
    usage=dict.fromkeys(METRICS,0)
    usage.update(subsets=1,owner_steps=1,oracle_calls=1,native_forwards=1)
    per={"contract":BUDGET,**usage}
    a={"members":["a"],"contributions":{"a":[1.]},"candidate":[1.],
       "assessment":{"verified":True,"utility":1.},"usage":dict(usage)}
    rr={"utility":1.,"core_calls":1,"oracle_calls":1,
        "serial_causal":{"contract":FOUR_POLICY,"budget":per,"planned":dict(usage),"actual":dict(usage),"attempts":[a]}}
    return rr,per


def test_readback_recomputes_candidate_oracle_and_usage():
    r,b=fixture()
    assert _check_attempts(r,lambda x:(x==(1.,),1.),b)==r["serial_causal"]["actual"]
    with pytest.raises(ContractError,match="independent assessment"):
        _check_attempts(r,lambda x:(False,0.),b)
    r["serial_causal"]["attempts"][0]["candidate"]=[-1.]
    with pytest.raises(ContractError,match="candidate"):_check_attempts(r,lambda x:(True,1.),b)


def test_readback_refuses_inflated_savings_accounting():
    r,b=fixture()
    r["serial_causal"]["actual"]["native_forwards"]=0
    with pytest.raises(ContractError,match="actual budget"):_check_attempts(r,lambda x:(True,1.),b)


def test_head_pin_includes_excluded_membership_and_revision():
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE social_heads_v1(session,owner,peer,revision,sha)")
    db.executemany("INSERT INTO social_heads_v1 VALUES(?,?,?,?,?)",[("s","a","",1,"a1"),("s","a","",2,"a2"),("s","b","a",1,"ba")])
    assert _head_pin(db,"s",["b","a"])==_hash([["a","",2,"a2"],["a","b",0,""],["b","",0,""],["b","a",1,"ba"]])
    assert _head_pin(db,"s",["b"])==_hash([["b","",0,""]])
    db.close()


def test_readback_requires_distinct_audit():
    live=Cooperation()
    try:
        with pytest.raises(ContractError,match="separate host"):
            read_serial_selection_evidence(live,live,"s","a"*64,[],dataset_sha256="b"*64,oracle_id="test")
    finally:live.close()
