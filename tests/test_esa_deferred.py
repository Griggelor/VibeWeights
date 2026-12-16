import numpy as np
import pytest
from vibeweights.esa_rounding import bf16_encode,bf16_decode
from vibeweights.esa_deferred import compare

def test_sub_ulp_updates_accumulate_when_deferred():
    p=bf16_encode(np.ones((2,3),np.float32))
    a=np.full((2,1),.001,np.float32);b=np.ones((3,1),np.float32)
    r=compare(p,a,b,(1,)*8,(1,8),(1,2))
    assert r["rows"][0]["immediate_relative_error"]==1
    assert r["rows"][1]["immediate_relative_error"]==1
    assert r["rows"][1]["deferred_relative_error"]<.03
    assert r["rows"][1]["counts"]["deferred_changed"]==6
    assert r["max_block_elements"]<=2

def test_zero_net_parent_identity_and_no_mutation():
    p=bf16_encode(np.array([[1.,-1.],[2.,-2.]],np.float32))
    a=np.full((2,1),.007,np.float32);b=np.ones((2,1),np.float32)
    old=p.copy()
    r=compare(p,a,b,(1,1,-1,-1),(1,4))
    q=r["rows"][-1]
    assert q["net_coefficient"]==0 and q["deferred_relative_error"] is None
    assert q["deferred_error_relative_parent"]==0 and q["counts"]["deferred_parent_bit_mismatch"]==0
    np.testing.assert_array_equal(p,old)

def test_immediate_matches_torch_fixture():
    torch=pytest.importorskip("torch")
    rng=np.random.default_rng(42)
    p=bf16_encode(rng.normal(size=(8,9)).astype(np.float32));a=rng.normal(size=(8,4)).astype(np.float32)*.001;b=rng.normal(size=(9,4)).astype(np.float32)
    signs=(1,1,-1,1)
    r=compare(p,a,b,signs,(4,))
    base=torch.from_numpy(bf16_decode(p));curr=base.to(torch.bfloat16)
    raw=torch.from_numpy(a@b.T)
    for s in signs:curr=(curr.float()+s*raw).to(torch.bfloat16)
    d=curr.float().double()-base.double()
    assert r["rows"][0]["norms"]["immediate_norm"]==pytest.approx(float(d.norm()))

def test_invalid_history_or_material():
    p=np.zeros((2,2),np.uint16);a=np.ones((2,1),np.float32)
    for s in ((0,),(),(1,)*65):
        with pytest.raises(ValueError):compare(p,a,a,s,(1,))
    with pytest.raises(ValueError):compare(p,a,a,(1,),(2,))
    with pytest.raises(ValueError):compare(p,a.astype(np.float64),a,(1,),(1,))
