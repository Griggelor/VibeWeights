import pytest
from vibeweights.abi import ContractError
from vibeweights.managed_serial_application import _weight_cap,_cases
from vibeweights.reachability_protocol import encode


def test_serial_managed_caps_and_qualification_distinctness():
    assert _weight_cap(0)==0
    with pytest.raises(ContractError):_weight_cap(True)
    p=[21,*encode(3,[(0,1),(1,2)],0,2)]
    with pytest.raises(ContractError):_cases([p]*32)
    with pytest.raises(ContractError):_cases([[]]*32)


def test_episode_integrity_failure_preserves_specific_cause(monkeypatch):
    import json
    import sqlite3
    from vibeweights import managed_serial_application as m
    from vibeweights.qwen3_fragments import _hash
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE social_episodes_v1(session,episode,spec_sha,receipt,receipt_sha)")
    r={"spec_sha256":"pin","session":"s","episode":"e","contract":"social-episodes-v1","verified":False,"released":None}
    db.execute("INSERT INTO social_episodes_v1 VALUES(?,?,?,?,?)",("s","e","pin",json.dumps(r),_hash(r)))
    def corrupt(*args):raise ContractError("serial receipt missing/pin")
    monkeypatch.setattr(m,"verify_history",corrupt)
    with pytest.raises(ContractError,match="serial receipt missing/pin"):m._episode(db,"s","e",{})
    db.close()
