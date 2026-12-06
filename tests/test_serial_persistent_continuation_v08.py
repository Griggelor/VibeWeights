"""Small transaction/identity guards; actual measured stores tested in CI."""
import sqlite3
import pytest
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_persistent_continuation import _checkpoint,TABLES,CONTRACT
from vibeweights.serial_persistent_revision import _source_guard

def test_checkpoint_binds_episode_receipt_and_previous():
    e={"session":"s"}
    c=_checkpoint(e,_hash("event"),1,_hash("prior"),{"new_episodes":113},"episode",_hash("receipt"),_hash("payload"))
    assert c["sequence"]==1 and c["episode"]=="episode"
    for k in ("previous_sha256","receipt_sha256","payload_sha256"):
        assert _hash(c)!=_hash({**c,k:"0"*64})

def test_continuation_tables_not_ignored_by_legacy_runtime():
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE old(row TEXT)")
    db.execute("INSERT INTO old VALUES('retained')")
    before=_source_guard(db,"s")
    for t in TABLES:db.execute("CREATE TABLE "+t+"(session TEXT)")
    assert _source_guard(db,"s",prefix_limits={})!=before
    assert _source_guard(db,"s",prefix_limits={},continuation_tables=TABLES)==before
    db.execute("UPDATE old SET row='changed'")
    assert _source_guard(db,"s",prefix_limits={},continuation_tables=TABLES)!=before
    db.close()
