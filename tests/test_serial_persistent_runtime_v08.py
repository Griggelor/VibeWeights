"""Reference unit gates; actual native lifecycle tested in the pinned probe."""
import sqlite3
import pytest
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_persistent_runtime import execution_grant, _base_rows, _head_pin, require_prepared
from vibeweights.serial_persistent_revision import _source_guard


def test_execution_grant_is_separate_and_frozen():
    e={"session":"s","current":_hash("population"),"execution_authorized":False}
    t={"event":e,"sha256":_hash(e)}
    g=execution_grant(t,authority_sha256=_hash("host"),verifier_sha256=_hash("verifier"),
                      oracle_id="test",max_new_episodes=5)
    assert g["authorize_frozen_execution"] is True and g["authorize_learning"] is False
    assert g["event_sha256"]==t["sha256"]
    with pytest.raises(ContractError,match="grant scope"):
        execution_grant(t,authority_sha256=_hash("host"),verifier_sha256=_hash("verifier"),
                        oracle_id="test",max_new_episodes=129)
    with pytest.raises(ContractError,match="grant scope"):
        execution_grant({**t,"sha256":"0"*64},authority_sha256=_hash("host"),
                        verifier_sha256=_hash("verifier"),oracle_id="test",max_new_episodes=5)


def test_distinct_source_and_audit_head_provenance():
    old={k:_hash(k) for k in ("a","b","c","d")}
    weights=[1.]+[0.]*31
    plan={"source_snapshot":{"owners":old},
          "qualified_population":{"cores":{**old,"learned":_hash("child")}},
          "migration":{"heads":[{"owner":"a","peer":"","weights":weights,
                        "source_revision":2,"source_sha256":_hash("old")}]},
          "audit":{"new_owner_heads":[{"owner":"learned","peer":"","weights":weights,
                        "revision":7,"sha256":_hash("audit")} ]}}
    bases=_base_rows(plan)
    assert len(bases)==25
    assert bases["a",""][3]=="source-projected"
    assert bases["learned",""][3]=="independent-audit"
    assert bases["a","learned"]==(tuple([0.]*32),0,"","neutral")
    pin=_head_pin(bases)
    bases["learned",""]=(tuple(weights),7,_hash("old"),"independent-audit")
    assert _head_pin(bases)!=pin


def test_prefix_guard_only_excludes_authorized_append_suffix():
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE social_episodes_v1(session TEXT, episode TEXT)")
    db.execute("CREATE TABLE social_heads_v1(session TEXT, w TEXT)")
    db.execute("INSERT INTO social_episodes_v1 VALUES('s','old')")
    db.execute("INSERT INTO social_heads_v1 VALUES('s','old')")
    old=_source_guard(db,"s")
    db.execute("INSERT INTO social_episodes_v1 VALUES('s','new')")
    db.execute("CREATE TABLE serial_persistent_runtime_checkpoints_v1(session TEXT)")
    assert _source_guard(db,"s",prefix_limits={"social_episodes_v1":1})==old
    db.execute("UPDATE social_heads_v1 SET w='changed'")
    assert _source_guard(db,"s",prefix_limits={"social_episodes_v1":1})!=old
    db.close()


def test_unprepared_execution_is_refused():
    with pytest.raises(ContractError,match="explicit frozen execution"):
        require_prepared(object(),"s","e",[1.],[21,1],"oracle",{},False,0,0,False,None,None,5,True,False,0)
