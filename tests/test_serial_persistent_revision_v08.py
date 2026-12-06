"""Bounded transition policy regression, actual journals tested separately."""
import sqlite3
import pytest
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_revisions import _decode, additive, history, PERSISTENT_POLICY
from vibeweights.serial_persistent_revision import _shape, _source_guard, target_spec
from vibeweights.managed_serial_application import IMPULSE

def specs():
    old = {"contract":"social-episodes-v1","width":32,"output_width":1,
           "cores":{k:_hash(k) for k in ("g","a","b","z")},
           "credit_policy":"serial-context-four-causal-v1","impulse_source_sha256":IMPULSE}
    qualified = {**old,"credit_policy":"serial-context-acquired-experiment-v1",
                 "cores":{**old["cores"],"learned":_hash("learned")},
                 "impulse_source_sha256":_hash("new-abi")}
    return old,target_spec({"qualified_population":qualified})

def test_exact_shape_and_no_generic_growth():
    old,new=specs()
    import json
    assert _decode(json.dumps(new),_hash(new)) == new
    assert _shape(old,new)
    assert not additive(old,new)
    assert not additive(new,{**new,"cores":{**new["cores"],"extra":_hash("extra")}})
    assert not _shape(old,{**new,"cores":{**new["cores"],"g":_hash("changed")}})
    assert not _shape(old,{**new,"impulse_source_sha256":IMPULSE})
    with pytest.raises(ContractError):
        _decode(json.dumps({**new,"cores":old["cores"]}),_hash({**new,"cores":old["cores"]}))

def test_guard_excludes_only_transition_rows():
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE social_population_revisions_v1(session TEXT,revision INTEGER,spec TEXT)")
    db.execute("CREATE TABLE social_population_revision_heads_v1(session TEXT,revision INTEGER)")
    db.execute("CREATE TABLE data(session TEXT,v TEXT)")
    db.execute("INSERT INTO social_population_revisions_v1 VALUES('s',1,'old')")
    db.execute("INSERT INTO social_population_revision_heads_v1 VALUES('s',1)")
    db.execute("INSERT INTO data VALUES('s','original')")
    before=_source_guard(db,"s")
    db.execute("INSERT INTO social_population_revisions_v1 VALUES('s',2,'new')")
    db.execute("UPDATE social_population_revision_heads_v1 SET revision=2")
    db.execute("CREATE TABLE social_serial_persistent_expansion_v1(session TEXT)")
    db.execute("INSERT INTO social_serial_persistent_expansion_v1 VALUES('s')")
    assert _source_guard(db,"s")==before
    db.execute("UPDATE data SET v='changed'")
    assert _source_guard(db,"s")!=before
    db.close()

def test_orphan_event_refused_without_genesis():
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE social_population_v1(session TEXT,contract TEXT,spec_sha TEXT)")
    db.execute("CREATE TABLE social_serial_persistent_expansion_v1(session TEXT)")
    db.execute("INSERT INTO social_serial_persistent_expansion_v1 VALUES('s')")
    with pytest.raises(ContractError,match="orphan"):
        history(db,"s")
    db.close()


def test_persistent_policy_requires_proof_bound_non_genesis_revision():
    import json
    _,new=specs()
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE social_population_v1(session TEXT,contract TEXT,spec_sha TEXT)")
    db.execute("INSERT INTO social_population_v1 VALUES(?,?,?)",("s",json.dumps(new),_hash(new)))
    with pytest.raises(ContractError,match="cannot be genesis"):
        history(db,"s")
    db.close()


def test_source_guard_preserves_episode_row_order():
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE episodes(ep TEXT PRIMARY KEY,receipt TEXT)")
    db.executemany("INSERT INTO episodes VALUES(?,?)",[("a","A"),("b","B")])
    before=_source_guard(db,"s")
    db.execute("DELETE FROM episodes WHERE ep='a'")
    db.execute("INSERT INTO episodes VALUES('a','A')")
    assert _source_guard(db,"s")!=before
    db.close()
