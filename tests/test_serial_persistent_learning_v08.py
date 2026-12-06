"""Isolated kernel tests; actual native state is verified by the pinned probe."""
import sqlite3
import pytest
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_persistent_learning import _step,schedule_for,baseline_guard,STEP,TABLES

def test_exact_fp32_step_from_imported_ancestry():
    base=(tuple([.5]+[0.]*31),114,_hash("actual-independent-head"),"independent-audit")
    e={"session":"s","transition_sha256":_hash("transition")}
    p=_hash("grant");cp=_hash("checkpoint");z=[1.]+[0.]*31
    row,update,next_head=_step(e,p,cp,"episode",("learned",""),base,base,z,1.)
    assert row["previous_sha256"]==row["base_sha256"]==base[2]
    assert row["base_origin"]=="independent-audit" and row["revision"]==115
    assert row["before"]==.5 and row["after"]==pytest.approx(.575)
    assert row["lr"]==.15 and update["sha256"]==_hash(row)==next_head[2]
    row2,u2,n2=_step(e,p,_hash("next-checkpoint"),"next",("learned",""),base,next_head,z,1.)
    assert row2["base_sha256"]==base[2] and row2["previous_sha256"]==next_head[2]
    assert n2[1]==116 and n2[3]==STEP and n2[0][0]>next_head[0][0]
    assert base[0][0]==.5
    with pytest.raises(ContractError,match="mutable owner"):
        _step(e,p,cp,"e",("old",""),base,base,z,1.)

def test_exact_schedule_and_no_held_to_practice():
    rows=[{"episode":"a","payload":[23,1],"learn":True,"seed":1},
          {"episode":"b","payload":[98,1],"learn":False,"seed":2}]
    s=schedule_for(rows)
    assert s[0]["payload_sha256"]==_hash([23,1]) and s[0]["learn"]
    with pytest.raises(ContractError,match="practice-before-held"):
        schedule_for(list(reversed(rows)))
    with pytest.raises(ContractError,match="practice-before-held"):
        schedule_for([rows[0],{**rows[1],"episode":"a"}])

def test_baseline_guard_includes_previous_journal_and_only_new_suffix():
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE social_episodes_v1(session TEXT, episode TEXT)")
    db.execute("CREATE TABLE prior_journal(pin TEXT)")
    db.execute("INSERT INTO social_episodes_v1 VALUES('s','historical')")
    db.execute("INSERT INTO prior_journal VALUES('original')")
    old=baseline_guard(db)
    for t in TABLES:db.execute("CREATE TABLE "+t+"(session TEXT)")
    db.execute("INSERT INTO social_episodes_v1 VALUES('s','new')")
    assert baseline_guard(db,prefix={"social_episodes_v1":1})==old
    db.execute("UPDATE prior_journal SET pin='tampered'")
    assert baseline_guard(db,prefix={"social_episodes_v1":1})!=old
    with pytest.raises(ContractError,match="cannot itself"):
        baseline_guard(db)
    db.close()
