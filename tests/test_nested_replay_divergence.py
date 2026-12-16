import sys
from pathlib import Path
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from diagnose_nested_replay_divergence import joint_snapshot

def test_nested_joint_transition_numeric_only():
    x=torch.tensor([.5,.5]);w=torch.tensor([1.,2.]);new=torch.tensor([1.,3.])
    local=dict(kind="publication",o="a",rev=1,ep="practice-1",prior="prior",stratified=True,
        heads={"publication":{("a",2):("practice-1","prior",[1.,2.],"old")}},
        u={"before":1.5,"after":1.5,"sha256":"old","fit":{"observations":2}},
        expected={"before":1.5,"after":2.,"sha256":"new","fit":{"observations":2}},
        weights=[1.,3.],digest="new",x=x,w=w,new=new,private={"text":"not emitted"})
    r=joint_snapshot(local)
    assert r["kind"]=="publication" and r["weight_bit_mismatches"]==1
    assert r["dot_diagnostic"]["after"]["binary64"]==2.
    assert r["fit_receipt_different_fields"]==[]
    assert "private" not in repr(r)
