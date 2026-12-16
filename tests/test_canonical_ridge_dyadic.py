from fractions import Fraction as F
import random
import pytest
from vibeweights.social_canonical_ridge_reference import fit
from vibeweights.social_canonical_ridge_integer import fit_integer
from vibeweights.social_canonical_ridge_dyadic import dyadic_gram,fit_dyadic

def test_exact_subnormal_and_mixed_scale_gram():
    x=[[F(1,2**149),F(-1,2),F(1,2**24)],[F(-3,2**149),F(1,4),F(-1,2**25)]]
    assert dyadic_gram(x)==[[sum((u*v for u,v in zip(a,b)),F(0)) for b in x] for a in x]
    with pytest.raises(ValueError):dyadic_gram([[F(1,3)]])
    with pytest.raises(ValueError):dyadic_gram([[F(1)],[F(1),F(0)]])

@pytest.mark.parametrize("n,width,seed",[(2,82,1),(16,130,2),(48,130,3)])
def test_exact_dense_weights(n,width,seed):
    rng=random.Random(seed)
    rows=[([rng.randrange(-8192,8193)/2**rng.randrange(17,21) for _ in range(width)],(-1.,0.,1.)[i%3]) for i in range(n)]
    args=(rows[-1],list(reversed(rows[:-1])))
    assert fit_dyadic(*args)==fit_integer(*args)==fit(*args)

def test_collinear_subnormal_features():
    rows=[([.5,2**-149,0.],1.),([.5,2**-148,0.],-1.),([.5,0.,0.],0.)]
    args=(rows[-1],list(reversed(rows[:-1])))
    assert fit_dyadic(*args)==fit(*args)
