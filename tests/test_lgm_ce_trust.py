import numpy as np
import pytest
from vibeweights.lgm_ce_trust import ce_geometry,balanced_weights,trust_step
from vibeweights.fsa_reference import logprob

def test_derivatives_and_token_weights():
    z=[np.array([.2,-.4,1.]),np.array([.7,.1,-.3])]
    j=[np.array([[1.,2.],[0.,-1.],[-1.,0.]]),np.array([[.2,0.],[-.3,1.],[.5,-.4]])]
    y=[1,0];w=balanced_weights([1,1],["known","unknown"])
    r=ce_geometry(z,j,y,w)
    def f(c):return -sum(a*logprob(x+d@c)[t] for x,d,t,a in zip(z,j,y,w))
    c=np.array([.2,-.3]);eps=1e-3
    assert (f(eps*c)-f(-eps*c))/(2*eps)==pytest.approx(r["gradient"]@c,rel=1e-6)
    assert (f(eps*c)+f(-eps*c)-2*f(np.zeros(2)))/eps**2==pytest.approx(c@r["hessian"]@c,rel=1e-6)
    assert np.isclose(balanced_weights([2,4,1],["known","known","unknown"]).sum(),1)
    np.testing.assert_allclose(ce_geometry(z,[a+4 for a in j],y,w)["hessian"],r["hessian"],atol=1e-13)

def test_trust_kkt_and_unconstrained_reference():
    g=np.array([1.,-2.]);h=np.array([[2.,.5],[.5,1.]]);f=np.array([[4.,-1.],[-1.,1.]])
    m=np.array([[2.,.3],[.3,1.]])
    r=trust_step(g,h,f,m,.1,.2,100.)
    np.testing.assert_allclose(r["coefficients"],np.linalg.solve(h+.2*f+.1*m,-g),atol=1e-12)
    assert r["multiplier"]==0
    q=trust_step(g,h,f,m,.1,.2,.05)
    assert q["material_norm"]==pytest.approx(.05,rel=1e-10)
    assert q["stationarity"]<1e-10 and q["multiplier"]>0
    assert q["predicted_ce_change"]<0

def test_zero_and_refusal():
    r=trust_step([0,0],np.eye(2),np.eye(2),np.eye(2),.1,0,.1)
    np.testing.assert_array_equal(r["coefficients"],[0,0])
    with pytest.raises(ValueError):trust_step([1,2],np.eye(2),np.eye(2),[[1,1],[1,1]],.1,0,.1)
    with pytest.raises(ValueError):trust_step([1,2],np.eye(2),[[1,2],[2,1]],np.eye(2),.1,1,.1)
