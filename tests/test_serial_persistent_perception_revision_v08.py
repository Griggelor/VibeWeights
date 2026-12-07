"""Complete source guard includes all old learning/checkpoint rows and schema."""
import sqlite3
import pytest
from vibeweights.abi import ContractError
from vibeweights.serial_persistent_perception_revision import full_guard,SCHEMA,HEAD

def test_full_guard_preserves_prior_learning_tables_and_schema():
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE serial_persistent_learning_steps_v1(sha TEXT)")
    db.execute("INSERT INTO serial_persistent_learning_steps_v1 VALUES('prior')")
    old=full_guard(db)
    for sql in SCHEMA.values():db.execute(sql)
    assert full_guard(db,extended=True)==old
    with pytest.raises(ContractError,match="extension schema"):full_guard(db)
    db.execute("UPDATE serial_persistent_learning_steps_v1 SET sha='changed'")
    assert full_guard(db,extended=True)!=old
    db.execute("DROP TABLE "+HEAD)
    db.execute("CREATE TABLE "+HEAD+"(wrong TEXT)")
    with pytest.raises(ContractError,match="extension schema"):full_guard(db,extended=True)
    db.close()
