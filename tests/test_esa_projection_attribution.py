import numpy as np
import pytest
from vibeweights.esa_rounding import bf16_encode
from vibeweights.esa_projection_attribution import reference_projection,attribution,round_bf16,vector_metrics

def test_exact_small_reference_and_rounding_annihilation():
    p=bf16_encode(np.array([[1.,8.],[8.,1.]],np.float32))
    a=np.full((2,1),.01);b=np.ones((2,1));x=np.array([1.,-1.])
    c=bf16_encode(np.array([[1.01,8.01],[8.01,1.01]],np.float32))
    y,d,q=reference_projection(p,c,x,a,b,block=1)
    np.testing.assert_array_equal(y,[-7.,7.]);np.testing.assert_array_equal(d,[0.,0.])
    np.testing.assert_allclose(q,[.0078125,-.0078125])
    base=round_bf16(y);factor=round_bf16(base+d);merged=round_bf16(y+q)
    r=attribution(p,c,x,a,b,base,factor,merged)
    assert r["weight_rounding_effect"]["reference_norm"]==0 and r["weight_rounding_effect"]["actual_norm"]>0
    assert r["weight_rounding_effect"]["relative_error"] is None
    assert r["factor_prediction_mismatches"]==0

def test_reference_matches_dense_oracle_rectangular():
    rng=np.random.default_rng(16)
    p=bf16_encode(rng.normal(size=(5,7)).astype(np.float32));c=bf16_encode(rng.normal(size=(5,7)).astype(np.float32))
    x=rng.normal(size=7);a=rng.normal(size=(5,3));b=rng.normal(size=(7,3))
    from vibeweights.esa_rounding import bf16_decode
    y,d,q=reference_projection(p,c,x,a,b,block=2)
    np.testing.assert_allclose(y,bf16_decode(p).astype(float)@x)
    np.testing.assert_allclose(d,(a@b.T)@x)
    np.testing.assert_allclose(q,(bf16_decode(c).astype(float)-bf16_decode(p).astype(float))@x)

def test_reject_bad_shapes_and_nonfinite():
    p=np.zeros((2,2),np.uint16)
    with pytest.raises(ValueError):reference_projection(p,p,np.ones(3),np.ones((2,1)),np.ones((2,1)))
    with pytest.raises(ValueError):vector_metrics([1],[np.inf])
