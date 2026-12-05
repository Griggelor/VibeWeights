"""Synthetic ledger controls, independent of the actual native probe."""
import json
import sqlite3

import pytest

from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_serial import CONTEXT_POLICY,FOUR_POLICY,BUDGET,METRICS
from vibeweights.social_revisions import (additive,append,history,create_revision_table,
    serial_expansion_shape,SERIAL_EXPANSION)


def test_serial_revision_requires_bound_event_and_proof():
    old={"contract":"social-episodes-v1","width":32,"output_width":1,"credit_policy":CONTEXT_POLICY,
        "impulse_source_sha256":"a"*64,"cores":{"g":"1"*64,"a":"2"*64,"z":"3"*64}}
    new={**old,"credit_policy":FOUR_POLICY,"cores":{**old["cores"],"b":"4"*64}}
    assert serial_expansion_shape(old,new) and not additive(old,new)
    assert not serial_expansion_shape(old,{**new,"cores":{**new["cores"],"g":"5"*64}})
    assert not serial_expansion_shape(new,old)
    db=sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE social_population_v1(session TEXT PRIMARY KEY,contract TEXT,spec_sha TEXT)")
        db.execute("INSERT INTO social_population_v1 VALUES(?,?,?)",("s",json.dumps(old),_hash(old)))
        create_revision_table(db)
        with pytest.raises(ContractError,match="must be additive"):append(db,"s",_hash(old),new)
        db.execute("INSERT INTO social_population_revisions_v1 VALUES(?,?,?,?,?)",("s",1,_hash(old),json.dumps(new),_hash(new)))
        db.execute("INSERT INTO social_population_revision_heads_v1 VALUES(?,?,?)",("s",1,_hash(new)))
        with pytest.raises(ContractError,match="revision ancestry"):history(db,"s")
        db.execute("CREATE TABLE social_serial_expansion_v1(session TEXT PRIMARY KEY,event TEXT,sha TEXT)")
        source={"population_sha256":_hash(old)}
        proof={"contract":"serial-four-prospective-qualification-v1","session":"s","qualified":True,
            "candidate":"b","parent_source":source,"prospective_spec":new,
            "materials":[{"bytes":100} for _ in range(4)]}
        e={"contract":SERIAL_EXPANSION,"session":"s","previous":_hash(old),"current":_hash(new),
            "owner":"b","proof":_hash(proof),"parent_source":source,"weight_budget_bytes":400,
            "serial_budget":{"contract":BUDGET,**dict.fromkeys(METRICS,1)}}
        db.execute("INSERT INTO social_serial_expansion_v1 VALUES(?,?,?)",("s",json.dumps(e),_hash(e)))
        with pytest.raises(ContractError,match="proof missing"):history(db,"s")
        db.execute("CREATE TABLE managed_serial_records_v1(session TEXT,sha TEXT,record TEXT,PRIMARY KEY(session,sha))")
        db.execute("INSERT INTO managed_serial_records_v1 VALUES(?,?,?)",("s",_hash(proof),json.dumps(proof)))
        assert history(db,"s")==[(old,_hash(old)),(new,_hash(new))]
        db.execute("UPDATE managed_serial_records_v1 SET record='{}'")
        with pytest.raises(ContractError,match="proof integrity"):history(db,"s")
        db.execute("UPDATE managed_serial_records_v1 SET record=?",(json.dumps(proof),))
        db.execute("DROP TABLE social_population_revisions_v1")
        with pytest.raises(ContractError,match="orphan revision"):history(db,"s")
    finally:db.close()
