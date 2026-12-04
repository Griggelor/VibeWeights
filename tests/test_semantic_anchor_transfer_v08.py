import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.semantic_anchor_bridge import fit_bridge,project,material
from vibeweights.semantic_transfer_protocol import generate,independent_truth,SPLITS

def test_semantic_pair_protocol():
    d=generate();assert d==generate()
    assert len(d["anchors"])==64 and len(d["rows"])==144
    seen=set()
    for sp,n in SPLITS.items():
        rows=[r for r in d["rows"] if r["split"]==sp]
        assert len(rows)==2*n and sum(r["expected"] for r in rows)==n
        keys={r["pair_id"] for r in rows};assert len(keys)==n and not seen&keys;seen|=keys
        for r in rows:assert independent_truth(r["text"])==r["expected"]

def test_anchor_fit_and_causal_wrong_pairing():
    rng=torch.Generator().manual_seed(156001)
    a=torch.randn(64,6,generator=rng,dtype=torch.float64)
    w=torch.randn(6,4,generator=rng,dtype=torch.float64)
    b=a@w+1.
    x=torch.randn(12,6,generator=rng,dtype=torch.float64)
    good=fit_bridge(a,b);bad=fit_bridge(a,b,mode="wrong-anchors")
    y=x@w+1.
    assert (project(good,x)-y).square().mean()<(project(bad,x)-y).square().mean()
    assert torch.equal(project(good,b,side="target"),b)
    rel=fit_bridge(a,b,mode="relative")
    assert project(rel,x).shape==(12,64) and project(rel,b,side="target").shape==(64,64)
    assert all(v.dtype==torch.float64 for v in material(good).values())
    with pytest.raises(ContractError):fit_bridge(a[:63],b)
    with pytest.raises(ContractError):project(good,b)
