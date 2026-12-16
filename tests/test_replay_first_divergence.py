import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from diagnose_replay_first_divergence import transition_snapshot

def test_local_failure_fields_without_private_content():
    local=dict(u={"before":.1,"after":.2,"sha256":"old"},expected={"before":.1,"after":.2000001,"sha256":"new"},
        o="observer-a",p="",rev=0,ep="practice-0",prior="",policy="test",
        heads={("observer-a","",1):("practice-0","",[1.,2.],"old")},weights=[1.,2.],digest="new",
        receipt={"private":"must not emit"})
    r=transition_snapshot(local)
    assert r["weight_bit_mismatches"]==0 and r["weight_numeric_exact"]
    assert r["different_receipt_fields"]==["after","sha256"]
    assert "private" not in repr(r)
    local["weights"]=[1.,3.]
    r=transition_snapshot(local)
    assert r["weight_bit_mismatches"]==1 and not r["weight_numeric_exact"]
    assert r["weight_max_abs_difference"]==1.
