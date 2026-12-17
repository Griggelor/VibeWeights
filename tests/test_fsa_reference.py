import numpy as np
import pytest
from vibeweights.fsa_reference import kl,conditional_gram,empirical_gram,interactions,reversion,logprob

def test_conditional_exact_and_finite_difference():
    z=np.array([.3,-.4,1.1])
    j=np.array([[1.,2.],[0.,-1.],[-1.,0.]])
    p=np.exp(logprob(z));g=conditional_gram(z,j)
    np.testing.assert_allclose(g,j.T@(np.diag(p)-np.outer(p,p))@j,atol=1e-14)
    np.testing.assert_allclose(g,empirical_gram(j-p@j,p),atol=1e-14)
    assert np.linalg.eigvalsh(g).min()>=-1e-14
    d=np.array([.2,-.4]);h=1e-3
    curvature=(kl(z,z+h*j@d)+kl(z,z-h*j@d))/h**2
    assert curvature==pytest.approx(d@g@d,rel=1e-6,abs=1e-8)
    np.testing.assert_allclose(conditional_gram(z,j+4),g,atol=1e-14)

def test_orthogonal_updates_can_compound_and_cancel():
    g=np.array([[1.,.75],[.75,1.]])
    a=interactions(g,np.eye(2))
    assert a["excess"]==.75 and a["total"]==1.75
    b=interactions(g,[[1.,0.],[-1.,0.]])
    assert b["total"]==0 and b["excess"]==-1
    assert interactions(g,[[0.,0.]])["total"]==0
    with pytest.raises(ValueError):interactions([[1,2],[2,1]],np.eye(2))

def test_prefix_not_knapsack_and_matched_displacement():
    d=np.array([1.,2.,1.,1.]);f=[4.,3.,4.,2.]
    r=reversion(d,f,2/7)
    assert r["indices"]==[0,2] and r["fraction"]==pytest.approx(2/7)
    np.testing.assert_allclose(r["candidate"]+r["removed"],d)
    np.testing.assert_allclose(np.linalg.norm(d-r["matched_scale"]*d)**2,np.linalg.norm(r["removed"])**2)
    assert reversion(d,[3,4,2,1],.2)["indices"]==[]
    assert reversion([0,0],[1,2],1)["matched_scale"]==1
    assert reversion(d,f,1)["fraction"]==1

@pytest.mark.parametrize("mode",["sensitivity","saliency","random"])
def test_fixed_budget_and_determinism(mode):
    rng=np.random.default_rng(42);d=rng.normal(size=31);f=rng.uniform(size=31)
    for e in [0,.001,.03,.1,1]:
        a=reversion(d,f,e,mode=mode,seed=5);b=reversion(d,f,e,mode=mode,seed=5)
        assert a["indices"]==b["indices"] and a["fraction"]<=e
        assert np.dot(a["removed"],a["removed"])<=e*np.dot(d,d)+1e-13
    with pytest.raises(ValueError):reversion(d,f,-1)
    with pytest.raises(ValueError):reversion(d,[float("nan")]*31,.1)
