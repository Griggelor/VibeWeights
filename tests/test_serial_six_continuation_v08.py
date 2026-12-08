"""Contract-only tests. Native continuation requires measured predecessor."""
import sqlite3
import pytest
from vibeweights.abi import ContractError
from vibeweights.serial_six_continuation import namespace,schedule_for,MAX_ORDINAL
from vibeweights.serial_six_plasticity import SCHEMA,MUTABLE,step_record,STEP
from vibeweights.serial_six_runtime import baseline_guard,APPEND,prefix_limits
from vibeweights.qwen3_fragments import _hash

def test_bounded_namespaces_keep_prior_segment_records():
    db=sqlite3.connect(":memory:")
    for t in APPEND:db.execute("CREATE TABLE "+t+"(value TEXT)")
    for sql in SCHEMA.values():db.execute(sql)
    previous_tables,previous_schema=namespace(2)
    for sql in previous_schema.values():db.execute(sql)
    db.execute("INSERT INTO "+previous_tables[2]+" VALUES('session',1,'prior')")
    limits=prefix_limits(db);before=baseline_guard(db,extension_schema={})
    current_tables,current_schema=namespace(3)
    assert not set(current_tables)&set(previous_tables)
    for sql in current_schema.values():db.execute(sql)
    assert baseline_guard(db,limits=limits,extension_schema=current_schema)==before
    db.execute("UPDATE "+previous_tables[2]+" SET sha='changed'")
    assert baseline_guard(db,limits=limits,extension_schema=current_schema)!=before
    for bad in (1,MAX_ORDINAL+1,"2",True):
        with pytest.raises(ContractError):namespace(bad)
    db.close()

def row(i,learn):
    return {"episode":f"new-{i}","payload":[24,i],"seed":i,"learn":learn}

def test_reusable_schedule_requires_explicit_owner_authority_and_held_suffix():
    assert len(schedule_for([row(0,False)],[]))==1
    assert [r["learn"] for r in schedule_for([row(0,True),row(1,False)],list(MUTABLE))]==[True,False]
    for rows,owners in (([row(0,True)],list(MUTABLE)),([row(0,True),row(1,False)],[]),
                       ([row(0,False),row(1,True)],list(MUTABLE)),([row(0,False)],["old"]),
                       ([row(0,False)],list(MUTABLE)),([row(0,False)]*2,[])):
        with pytest.raises(ContractError):schedule_for(rows,owners)

def test_second_segment_step_uses_evolved_not_admission_basis():
    original=(tuple([.75]+[0.]*31),76,"1"*64,"imported")
    key=("learned-second","");g={"session":"session","mutable_owners":["learned-second"]}
    z=[1.]+[0.]*31
    _,u,evolved=step_record(g,"2"*64,"3"*64,"first",key,original,original,z,1.)
    r,u2,final=step_record(g,"4"*64,"5"*64,"second",key,evolved,evolved,z,1.)
    assert final[1]==78 and r["previous_sha256"]==r["base_sha256"]==u["sha256"]
    assert r["base_origin"]==STEP and r["base_weights_sha256"]==_hash(list(evolved[0]))
    assert final[0][0]>evolved[0][0]>original[0][0] and final[2]==u2["sha256"]

def test_original_schema_constants_are_exact_and_executable():
    from vibeweights.serial_six_plasticity import EVENT,JOURNAL,HEAD,STEPS
    assert tuple(SCHEMA)==(EVENT,JOURNAL,HEAD,STEPS)
    db=sqlite3.connect(":memory:")
    for name,sql in SCHEMA.items():
        assert sql.startswith("CREATE TABLE "+name+"(")
        db.execute(sql)
        assert db.execute("SELECT sql FROM sqlite_master WHERE name=?",(name,)).fetchone()==(sql,)
    db.close()


def test_historical_verifier_remains_bound_across_successor_segments(monkeypatch):
    from pathlib import Path
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]/"scripts"))
    from probe_graph_serial_six_continuation import bind_episode_verifier
    mapping={"dev210-practice-0":{"payload":[23,1],"expected":1}}
    original=bind_episode_verifier(mapping,lambda r:r["expected"],"historical payload")
    mapping.clear()
    mapping["dev220-segment-2-0"]={"payload":[24,2],"expected":-1}
    second=bind_episode_verifier(mapping,lambda r:r["expected"],"second payload")
    mapping={"dev220-segment-3-0":{"payload":[24,3],"expected":1}}
    third=bind_episode_verifier(mapping,lambda r:r["expected"],"third payload")
    assert original("dev210-practice-0",[23,1])==1
    assert second("dev220-segment-2-0",[24,2])==-1
    assert third("dev220-segment-3-0",[24,3])==1
    with pytest.raises((ContractError,ValueError,AssertionError),match="historical payload"):
        original("dev220-segment-2-0",[24,2])
    with pytest.raises((ContractError,ValueError,AssertionError),match="second payload"):
        second("dev220-segment-2-0",[24,3])
