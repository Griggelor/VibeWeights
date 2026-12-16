import numpy as np
import pytest
from vibeweights.esa_route_metrics import route_metrics

def test_route_metrics_measure_delta_not_full_output():
    b=np.array([100.,200.,300.])
    f=b+np.array([1.,2.,3.])
    m=b+np.array([0.,0.,0.])
    r=route_metrics(b,f,m)
    assert r["merged_vs_factor_delta_relative"]==1
    assert r["factor_changed"]==3 and r["merged_changed"]==0 and r["delta_cosine"] is None

def test_identical_and_zero_route():
    b=np.array([1.,2.])
    r=route_metrics(b,b,b)
    assert r["merged_vs_factor_delta_relative"] is None and r["route_mismatch"]==0
    q=route_metrics(b,b+1,b+1)
    assert q["merged_vs_factor_delta_relative"]==0 and q["delta_cosine"]==pytest.approx(1)

def test_reject_bad_outputs():
    with pytest.raises(ValueError):route_metrics([1],[1,2],[1])
    with pytest.raises(ValueError):route_metrics([1],[np.nan],[1])
