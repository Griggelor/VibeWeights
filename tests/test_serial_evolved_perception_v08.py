import sqlite3
import pytest
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_evolved_perception import guard,SCHEMA,proposal_registry
from vibeweights.serial_six_runtime import APPEND

def test_full_guard_includes_appended_rows_and_exact_extension():
    db=sqlite3.connect(":memory:")
    for t in APPEND:db.execute("CREATE TABLE "+t+"(value TEXT)")
    db.execute("INSERT INTO "+APPEND[0]+" VALUES('old')")
    old=guard(db)
    for sql in SCHEMA.values():db.execute(sql)
    assert guard(db,extended=True)==old
    db.execute("INSERT INTO "+APPEND[0]+" VALUES('unexpected')")
    assert guard(db,extended=True)!=old
    db.execute("DELETE FROM "+APPEND[0]+" WHERE value='unexpected'")
    assert guard(db,extended=True)==old
    db.close()

def test_neutral_additive_registry_only():
    old={"21":28,"24":16};new={**old,"26":17}
    h={(str(a),str(b)):(tuple([0.]*32),0,"","") for a in range(6) for b in range(6)}
    r={"outcome":"PROPOSED_ONLY","proposals":[{"context":26,"slot":17,"neutral_in_all_heads":True}],
       "original_registry":old,"proposed_registry":new,"proposed_impulse_sha256":_hash(["numeric-leading-symbol-registry-v1",new])}
    assert proposal_registry(old,h,r)==new
    bad={**r,"proposed_registry":{"21":0,"24":16,"26":17}}
    with pytest.raises(ContractError):proposal_registry(old,h,bad)
    h["0","0"]=(tuple([0.]*17+[1.]+[0.]*14),0,"","")
    with pytest.raises(ContractError):proposal_registry(old,h,r)


def test_all_old_registry_probes_use_valid_transport(monkeypatch):
    from pathlib import Path
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]/"scripts"))
    from probe_graph_serial_evolved_perception import registry_probes
    from vibeweights.serial_perception_migration import encode
    old={"21":28,"22":10,"23":11,"24":16,"77":1,"98":29,"99":30}
    new={**old,"26":17}
    probes=registry_probes(old)
    assert len(probes)==7
    assert [encode(old,p) for p in probes]==[encode(new,p) for p in probes]
    with pytest.raises(ContractError,match="reachability input"):
        encode(old,[21,0])
