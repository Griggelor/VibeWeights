from fractions import Fraction as F
import random
import pytest
from vibeweights.social_canonical_ridge_reference import fit,_solve
from vibeweights.social_canonical_ridge_integer import solve_integer,fit_integer

def dense_rows(n,width,seed):
    rng=random.Random(seed)
    # Exact dyadic binary32 operands, norm <=1 at width130, dense and
    # varied exponents; no host BLAS or random float distribution.
    return [([rng.randrange(-8192,8193)/2**rng.randrange(17,21) for _ in range(width)],
             (-1.,0.,1.)[i%3]) for i in range(n)]

def test_exact_spd_and_refusals():
    a=[[F(3,7),F(1,11)],[F(1,11),F(2,5)]];y=[F(1,3),F(-2,3)]
    assert solve_integer(a,y)==_solve(a,y)
    assert solve_integer([[F(3,7)]],[F(-2,5)])==[F(-14,15)]
    with pytest.raises(ValueError):solve_integer([[F(0)]],[F(1)])
    with pytest.raises(ValueError):solve_integer([[F(1),F(1)],[F(1),F(1)]],[F(1),F(1)])

@pytest.mark.parametrize("n,width,seed",[(1,130,1),(8,82,2),(17,130,3),(48,130,4)])
def test_dense_exact_same_receipts(n,width,seed):
    rows=dense_rows(n,width,seed)
    assert fit_integer(rows[-1],list(reversed(rows[:-1])))==fit(rows[-1],list(reversed(rows[:-1])))

def test_collinear_and_dedup_selection():
    rows=dense_rows(8,82,5)
    x,y=rows[0];rows.extend([(x,y),(x,1.),(x,0.)])
    assert fit_integer(rows[-1],list(reversed(rows[:-1])))==fit(rows[-1],list(reversed(rows[:-1])))
