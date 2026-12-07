"""Admission-only revision4: test guard mechanics without fabricating proof."""
import sqlite3
import pytest
from vibeweights.abi import ContractError
from vibeweights import social_revisions as revisions
from vibeweights.serial_seven_admission import guard,raw,SCHEMA,TABLE,POLICY,PREVIOUS,CURRENT

def fixture():
    db=sqlite3.connect(":memory:")
    revisions.create_revision_table(db)
    old={"contract":"social-episodes-v1","cores":{f"p{i}":str(i)*64 for i in range(1,7)},
         "credit_policy":"serial-context-six-persistent-v1","width":32,"output_width":1,"impulse_source_sha256":"a"*64}
    event={"session":"test","previous":PREVIOUS,"current":CURRENT,
           "spec":{**old,"credit_policy":POLICY,"cores":{**old["cores"],"learned-temporal":"b"*64}}}
    db.execute("INSERT INTO social_population_revisions_v1 VALUES(?,?,?,?,?)",("test",3,"c"*64,raw(old),PREVIOUS))
    db.execute("INSERT INTO social_population_revision_heads_v1 VALUES(?,?,?)",("test",3,PREVIOUS))
    db.execute("CREATE TABLE unrelated(id INTEGER PRIMARY KEY, payload TEXT)")
    db.execute("INSERT INTO unrelated VALUES(?,?)",(1,"immutable"))
    db.commit()
    return db,event,old

def test_admission_guard_only_normalizes_explicit_cas():
    db,e,_=fixture();base=guard(db)
    db.execute("BEGIN IMMEDIATE")
    db.execute(SCHEMA)
    db.execute("INSERT INTO "+TABLE+" VALUES(?,?,?)",("test","fixture-only","0"*64))
    db.execute("INSERT INTO social_population_revisions_v1 VALUES(?,?,?,?,?)",("test",4,PREVIOUS,raw(e["spec"]),CURRENT))
    db.execute("UPDATE social_population_revision_heads_v1 SET revision=4,spec_sha=? WHERE session='test'",(CURRENT,))
    assert guard(db,event=e)==base
    with pytest.raises(ContractError):guard(db)
    db.execute("UPDATE unrelated SET payload='tampered'")
    assert guard(db,event=e)!=base
    db.execute("UPDATE social_population_revision_heads_v1 SET revision=5 WHERE session='test'")
    with pytest.raises(ContractError):guard(db,event=e)
    db.rollback()
    assert guard(db)==base
    assert not db.in_transaction

def test_seven_policy_is_not_generic_growth_or_genesis():
    db,e,old=fixture()
    from vibeweights.qwen3_fragments import _hash
    new=e["spec"];assert revisions._decode(raw(new),_hash(new))==new
    assert not revisions.additive(old,new)
    larger={**new,"cores":{**new["cores"],"other":"c"*64}}
    assert not revisions.additive(new,larger)
    with pytest.raises(ContractError):revisions._decode(raw(larger),_hash(larger))
    db.execute("CREATE TABLE social_population_v1(session TEXT PRIMARY KEY,contract TEXT,spec_sha TEXT)")
    db.execute("INSERT INTO social_population_v1 VALUES(?,?,?)",("new",raw(new),_hash(new)))
    with pytest.raises(ContractError,match="cannot be genesis"):revisions.history(db,"new")

def test_old_policy_counts_not_relaxed():
    _,e,old=fixture()
    from vibeweights.qwen3_fragments import _hash
    assert revisions._decode(raw(old),_hash(old))==old
    wrong={**old,"cores":e["spec"]["cores"]}
    with pytest.raises(ContractError):revisions._decode(raw(wrong),_hash(wrong))
