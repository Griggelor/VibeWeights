import numpy as np
import pytest
from vibeweights.lgm_reference import solve,displacement
from vibeweights.fsa_reference import conditional_gram

def test_closed_form_and_zero():
    r=solve(np.eye(2),[2,4],1)
    np.testing.assert_allclose(r["coefficients"],[1,2])
    np.testing.assert_array_equal(solve([[1,1]],[0],1)["coefficients"],[0,0])

def test_independent_normal_equations_and_signed_cross():
    a=np.array([[1.,2.],[3.,1.],[2.,-1.]])
    b=np.array([1.,2.,3.])
    g=conditional_gram([0.,1.,2.],[[1.,-1.],[0.,0.],[-1.,1.]])
    assert g[0,1]<0
    for mu in (0.,.1,1.,10.):
        r=solve(a,b,.2,mu,g)
        expected=np.linalg.solve(a.T@a+.2*np.eye(2)+mu*g,a.T@b)
        np.testing.assert_allclose(r["coefficients"],expected,atol=1e-12)
        assert r["stationarity"]<1e-10
    assert solve(a,b,.2,10,g)["fisher"]<=solve(a,b,.2,0,g)["fisher"]

def test_rank_deficiency_and_nonorthogonal_material():
    r=solve([[1.,1.],[1.,1.]],[2.,2.],1e-8)
    np.testing.assert_allclose(r["coefficients"],[1.,1.],atol=1e-7)
    np.testing.assert_allclose(displacement([[1,1],[0,0]],[1,-1]),[0,0])

@pytest.mark.parametrize("lam,mu,g",[(0,0,None),(1,-1,None),(1,1,None),(1,1,[[1,2],[0,1]]),(1,1,[[1,2],[2,1]]),(float("nan"),0,None)])
def test_refusals(lam,mu,g):
    with pytest.raises(ValueError):solve(np.eye(2),[1,2],lam,mu,g)

def test_matched_material_control():
    a=np.eye(2);b=np.array([1.,1.]);g=np.diag([100.,1.])
    base=solve(a,b,.1)["coefficients"]
    c=solve(a,b,.1,1,g)["coefficients"]
    matched=base*np.linalg.norm(c)/np.linalg.norm(base)
    assert c@g@c<matched@g@matched
    assert np.isclose(np.linalg.norm(c),np.linalg.norm(matched))
