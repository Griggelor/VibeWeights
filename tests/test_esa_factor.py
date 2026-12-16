import numpy as np
import pytest
from vibeweights.esa_factor import FactorStream, compact_svd, relative_factor_error


def test_small_core_svd_rectangular_and_wide_factors():
    rng=np.random.default_rng(14)
    a,b=rng.normal(size=(5,8)),rng.normal(size=(7,8))
    u,s,v=compact_svd(a,b)
    np.testing.assert_allclose((u*s)@v.T,a@b.T,atol=1e-12)


def test_cancellation_and_drift_with_rescue():
    eye=np.eye(3)
    xs=[(2*eye[:,0:1],eye[:,0:1]),(-2*eye[:,0:1],eye[:,0:1]),
        (3*eye[:,1:2],eye[:,1:2])]
    t=FactorStream(1,2,1)
    for a,b in xs:
        t.add(a,b)
    for i,x in enumerate(xs):
        assert relative_factor_error(x,t.reconstruct(i))<1e-12


def test_shared_subspace_and_actual_native_shape_small_svd_only(monkeypatch):
    shapes=[]
    original_svd=np.linalg.svd
    def audited_svd(a,*args,**kwargs):
        shapes.append(a.shape)
        assert max(a.shape)<=32
        return original_svd(a,*args,**kwargs)
    monkeypatch.setattr(np.linalg,"svd",audited_svd)
    rng=np.random.default_rng(15)
    u=rng.normal(size=(3072,4))
    v=rng.normal(size=(8192,4))
    xs=[(u@rng.normal(size=(4,4)),v) for _ in range(3)]
    t=FactorStream(4,8)
    for a,b in xs:
        t.add(a,b)
    assert shapes and t.state_bytes()<=8*((3072+8192)*(8+4)+3*16)
    for i,x in enumerate(xs):
        assert relative_factor_error(x,t.reconstruct(i))<1e-11


def test_immutable_inputs_and_failed_add():
    a,b=np.eye(4)[:,:2].copy(),np.eye(5)[:,:2].copy()
    old=(a.copy(),b.copy())
    t=FactorStream(2,2)
    t.add(a,b)
    a[:]=0
    b[:]=0
    got=t.reconstruct(0)
    got[0][:]=0
    got[1][:]=0
    size=t.state_bytes()
    with pytest.raises(ValueError):
        t.add(np.ones((4,2)),np.ones((6,2)))
    with pytest.raises(ValueError):
        t.add(np.ones((4,17)),np.ones((5,17)))
    with pytest.raises(ValueError):
        t.add(np.full((4,2),np.nan),np.ones((5,2)))
    assert t.state_bytes()==size
    assert relative_factor_error(old,t.reconstruct(0))<1e-12


def test_no_guarantee_on_independent_subspaces():
    u=np.eye(4)
    t=FactorStream(1,2)
    xs=[(u[:,0:1],u[:,0:1]),(2*u[:,1:2],u[:,1:2])]
    for a,b in xs:
        t.add(a,b)
    assert relative_factor_error(xs[0],t.reconstruct(0))==pytest.approx(1)


def test_reject_invalid_contract():
    with pytest.raises(ValueError):
        FactorStream(3,2)
    with pytest.raises(ValueError):
        FactorStream(1,17)
    with pytest.raises(ValueError):
        FactorStream(1,1,-1)
