import numpy as np
import pytest
from vibeweights.esa_reference import StreamingSubspace
from vibeweights.esa_budget import SketchSubspace, cohorts, orders, configs, tensor_bytes, evaluate


def test_sketch_exact_scatter_for_untruncated_non_degenerate_subspaces():
    xs = cohorts()["nonorthogonal_drift"]
    a,b = StreamingSubspace(2,"scatter"),SketchSubspace(2,sketch_rank=8)
    for x in xs:
        a.add(x)
        b.add(x)
    np.testing.assert_allclose(a.accum[0],b.accum[0]@b.accum[0].T,atol=1e-10)
    np.testing.assert_allclose(a.accum[1],b.accum[1]@b.accum[1].T,atol=1e-10)
    for t in (a,b):
        assert np.isfinite(t.reconstruct(0)).all()
    # Full-scatter equivalence of stored scatter, not arbitrary degenerate bases.


def test_sketch_budget_and_input_validation():
    t = SketchSubspace(2,"rescue",1,4)
    xs = cohorts()["shared_family_12"]
    for i,x in enumerate(xs):
        t.add(x)
        assert t.state_bytes()==tensor_bytes(8,12,i+1,"sketch_rescue",2,1,4)
    before=t.reconstruct(0).copy()
    with pytest.raises(ValueError):
        t.add(np.zeros((8,11)))
    np.testing.assert_array_equal(before,t.reconstruct(0))
    with pytest.raises(ValueError):
        SketchSubspace(2,sketch_rank=1)


@pytest.mark.parametrize("arm,r,s,h",[("individual_svd",2,0,0),("sum_none",2,0,0),
    ("scatter_none",2,0,0),("sketch_none",2,0,4),("sum_arrival",2,1,0),
    ("sum_rescue",2,1,0),("scatter_rescue",2,1,0),("sketch_rescue",2,1,4)])
def test_cost_formula_matches_arrays_for_all_arms(arm,r,s,h):
    xs=cohorts()["mixed_rotated"]
    steps=evaluate(xs,(0,2,1),arm,r,s,h)
    assert [x["bytes"] for x in steps]==[tensor_bytes(8,12,k,arm,r,s,h) for k in range(1,4)]


def test_fixed_cohorts_and_eligible_configs():
    for xs in cohorts().values():
        assert len(orders(len(xs)))==6
        assert all(sorted(o)==list(range(len(xs))) for o in orders(len(xs)))
        c=list(configs(8,12,len(xs),2048))
        assert c and len(c)==len(set(c))
        assert all(size<=2048 for *_,size in c)
    assert not any(a.startswith("scatter") for a,*_ in configs(8,12,3,1024))
    assert any(a.startswith("sketch") for a,*_ in configs(8,12,3,1024))
