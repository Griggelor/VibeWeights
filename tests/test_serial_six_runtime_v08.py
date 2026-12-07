import sqlite3
import pytest
from vibeweights.abi import ContractError
from vibeweights.serial_six_runtime import schedule_for,baseline_guard,prefix_limits,APPEND,SCHEMA
from vibeweights.social_serial import SIX_PERSISTENT_POLICY,POLICIES

def test_admitted_prefix_guard_excludes_only_new_suffix_and_exact_schema():
    db=sqlite3.connect(":memory:")
    for t in APPEND:db.execute("CREATE TABLE "+t+"(value TEXT)")
    db.execute("CREATE TABLE social_heads_v1(value TEXT)")
    for t in (*APPEND,"social_heads_v1"):db.execute("INSERT INTO "+t+" VALUES('old')")
    limits=prefix_limits(db);before=baseline_guard(db)
    for sql in SCHEMA.values():db.execute(sql)
    for t in APPEND:db.execute("INSERT INTO "+t+" VALUES('new')")
    assert baseline_guard(db,limits=limits)==before
    db.execute("UPDATE social_heads_v1 SET value='changed'")
    assert baseline_guard(db,limits=limits)!=before
    db.close()

def test_execution_schedule_exact_bounded_and_distinct():
    assert SIX_PERSISTENT_POLICY in POLICIES
    rows=[{"episode":"run-a","payload":[24,1],"seed":21801}]
    assert len(schedule_for(rows))==1
    with pytest.raises(ContractError,match="unique"):schedule_for(rows*2)
    with pytest.raises(ContractError,match="bound"):schedule_for(rows*17)
