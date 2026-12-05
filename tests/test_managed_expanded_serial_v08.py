"""Isolate cross-revision prefix and head ancestry checks from native IO."""
import json
import sqlite3

import pytest

from vibeweights.abi import ContractError
from vibeweights import managed_expanded_serial as m
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_serial import CONTEXT_POLICY,FOUR_POLICY


def test_expanded_boundary_rejects_reordered_and_rewritten_prefix(monkeypatch):
    old={"width":32,"cores":{"g":"1"*64,"a":"2"*64,"z":"3"*64},"credit_policy":CONTEXT_POLICY}
    new={**old,"credit_policy":FOUR_POLICY,"cores":{**old["cores"],"b":"4"*64}}
    chain=[(old,_hash(old)),(new,_hash(new))]
    monkeypatch.setattr(m,"history",lambda db,s:chain)
    monkeypatch.setattr(m,"residency_snapshot",lambda *a:None)
    db=sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE social_episodes_v1(session,episode)")
        db.executemany("INSERT INTO social_episodes_v1 VALUES(?,?)",[("s","old"),("s","new")])
        db.execute("CREATE TABLE social_heads_v1(session,owner,peer,revision,episode,previous,weights,sha)")
        weights=[0.1]*32
        first=_hash(["s","g","",1,"old","",weights])
        second=_hash(["s","g","",2,"new",first,weights])
        db.executemany("INSERT INTO social_heads_v1 VALUES(?,?,?,?,?,?,?,?)",[
            ("s","g","",1,"old","",json.dumps(weights),first),
            ("s","g","",2,"new",first,json.dumps(weights),second)])
        a={"members":["g"],"updates":[{"owner":"g","peer":"","revision":1,"sha256":first}]}
        b={"population_sha256":chain[1][1],"members":["g"],"updates":[{"owner":"g","peer":"","revision":2,"sha256":second}]}
        records={"old":(a,_hash(a)),"new":(b,_hash(b))}
        monkeypatch.setattr(m,"_episode",lambda db,s,ep,spec:records[ep])
        event={"parent_source":{"episodes":1,"episode_chain_sha256":_hash([["old",_hash(a)]]),
            "head_revisions":1,"head_chain_sha256":_hash([["g","",1,first]])}}
        result=m._boundary(db,"s",chain,event)
        assert result["episodes"]==2 and result["head_revisions"]==2 and result["population_sha256"]==chain[1][1]
        records["old"]=(a,"0"*64)
        with pytest.raises(ContractError,match="episode prefix"):m._boundary(db,"s",chain,event)
        records["old"]=(a,_hash(a))
        altered={"parent_source":{**event["parent_source"],"head_chain_sha256":"0"*64}}
        with pytest.raises(ContractError,match="head prefix"):m._boundary(db,"s",chain,altered)
        db.execute("DELETE FROM social_episodes_v1 WHERE episode='old'")
        db.execute("INSERT INTO social_episodes_v1 VALUES('s','old')")
        with pytest.raises(ContractError,match="historical revision order"):m._boundary(db,"s",chain,event)
    finally:db.close()
