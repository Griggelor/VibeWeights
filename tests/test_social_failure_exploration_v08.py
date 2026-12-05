import json
import sqlite3
import pytest
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_failure_exploration import requests,verify_requests,POLICY


def test_local_request_ignores_frozen_evaluation_and_other_context():
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE social_episodes_v1(session,episode,spec_sha,receipt,receipt_sha)")
    def add(ep,imp,credit,learn=True):
        r={"session":"s","episode":ep,"impulse":imp,"updates":[{"owner":"a","peer":"","reward":credit,"revision":1}] if learn else [],
            "serial_causal":{"activation_credit":{"a":credit}}}
        db.execute("INSERT INTO social_episodes_v1 VALUES(?,?,?,?,?)",("s",ep,"pin",json.dumps(r),_hash(r)))
        return r
    bad=add("bad",[1.,0.],0.)
    add("other",[0.,1.],1.)
    add("frozen",[1.,0.],1.,False)
    want=[{"owner":"a","episode":"bad","receipt_sha256":_hash(bad),"activation_credit":0.,"revision":1}]
    assert requests(db,"s",[1.,0.],["a","b"])==want
    r={"session":"s","episode":"current","impulse":[1.,0.],"self_activated":["a"],"scores":{"a":.8,"b":0.},
        "members":["a","b"],"shot_ids":["b"],"failure_exploration":{"contract":POLICY,"requests":want,"triggered":True,
            "available":["b"],"seed":0,"member_budget":3,"selected":["b"]}}
    db.execute("INSERT INTO social_episodes_v1 VALUES(?,?,?,?,?)",("s","current","pin",json.dumps(r),_hash(r)))
    verify_requests(db,r)
    r["failure_exploration"]["requests"]=[]
    with pytest.raises(ContractError):verify_requests(db,r)
    add("good",[1.,0.],1.)
    assert requests(db,"s",[1.,0.],["a"])==[]
    db.close()


def test_source_corruption_refused():
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE social_episodes_v1(session,episode,spec_sha,receipt,receipt_sha)")
    db.execute("INSERT INTO social_episodes_v1 VALUES('s','bad','pin','{}','wrong')")
    with pytest.raises(ContractError):requests(db,"s",[1.],["a"])
    db.close()
