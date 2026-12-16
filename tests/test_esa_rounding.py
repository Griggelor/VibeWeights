import numpy as np
import pytest
from vibeweights.esa_rounding import bf16_encode,bf16_decode,materialize,audit,digest


def test_rne_ties_and_signed_zero():
    x=np.array([0x3f808000,0x3f818000,0xbf808000,0xbf818000,
                0x00008000,0x00018000,0x80000000],dtype=np.uint32).view(np.float32)
    bits=bf16_encode(x)
    np.testing.assert_array_equal(bits,np.array([0x3f80,0x3f82,0xbf80,0xbf82,0,2,0x8000],np.uint16))
    np.testing.assert_array_equal(bf16_encode(bf16_decode(bits)),bits)


def test_native_torch_bf16_cast_if_installed():
    torch=pytest.importorskip("torch")
    rng=np.random.default_rng(7)
    a=rng.standard_normal((80,91)).astype(np.float32)
    native=torch.from_numpy(a).to(torch.bfloat16).view(torch.int16).numpy().view(np.uint16)
    np.testing.assert_array_equal(bf16_encode(a),native)


def test_exact_predicted_identity_and_altered_child():
    p=bf16_encode(np.ones((3,4),np.float32))
    a=np.full((3,1),.01,np.float32)
    b=np.ones((4,1),np.float32)
    child=materialize(p,a,b,(2,3))
    r=audit(p,a,b,child,(2,3))
    assert r["predicted_bits_exact"] and r["counts"]["changed"]==12
    assert r["max_block_elements"]<=6 and r["parent_sha256"]==digest(p)
    before=p.copy()
    child[0,0]=p[0,0]
    q=audit(p,a,b,child,(2,3))
    assert q["counts"]["bit_mismatch"]==q["counts"]["numeric_mismatch"]==1
    assert q["counts"]["annihilated"]==1
    np.testing.assert_array_equal(p,before)


def test_rounding_can_increase_rank_and_annihilate():
    p=bf16_encode(np.array([[1.,8.],[8.,1.]],np.float32))
    a=np.full((2,1),.01,np.float32);b=np.ones((2,1),np.float32)
    c=materialize(p,a,b)
    delta=bf16_decode(c)-bf16_decode(p)
    assert np.linalg.matrix_rank(a@b.T)==1 and np.linalg.matrix_rank(delta)==2
    assert audit(p,a,b,c)["counts"]["annihilated"]==2


def test_zero_update_and_signed_zero_mismatch():
    p=np.array([[0,0x8000]],np.uint16)
    a=np.zeros((1,1),np.float32);b=np.ones((2,1),np.float32)
    c=materialize(p,a,b)
    c[0,0]^=np.uint16(0x8000)
    r=audit(p,a,b,c)
    assert r["rounding_relative_error"] is None
    assert r["counts"]["bit_mismatch"]==1 and r["counts"]["numeric_mismatch"]==0


def test_invalid_material_fails_closed():
    p=bf16_encode(np.ones((3,4),np.float32));a=np.ones((3,1),np.float32);b=np.ones((4,1),np.float32)
    for v in (np.inf,np.nan,np.finfo(np.float32).max):
        with pytest.raises(ValueError):
            bf16_encode(np.array([v],np.float32))
    with pytest.raises(ValueError): materialize(p,a.astype(np.float64),b)
    with pytest.raises(ValueError): materialize(p,a,b,(0,1))
    with pytest.raises(ValueError): audit(p,a,b,p[:2])
    with pytest.raises(ValueError): audit(p,a,b,None)
    with pytest.raises(ValueError): audit(p,a,b,np.full_like(p,0x7f80))
    with pytest.raises(ValueError): materialize(np.full_like(p,0x7fc0),a,b)
