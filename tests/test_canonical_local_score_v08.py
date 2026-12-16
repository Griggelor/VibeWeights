"""Independent rational-distance check of exact FP32 scalar rounding."""
from fractions import Fraction
import random,struct,math
import pytest
from vibeweights.abi import ContractError
from vibeweights.canonical_local_score import dot,units

def bits(x):return int.from_bytes(struct.pack('>f',x),'big')
def value(b):return struct.unpack('>f',b.to_bytes(4,'big'))[0]

def check_nearest(a,b):
    exact=sum((Fraction(x)*Fraction(y) for x,y in zip(a,b,strict=True)),Fraction())
    result=dot(a,b);m=abs(result);n=bits(m)
    # Independent adjacent representable values, rational exact distances.
    distance=abs(abs(exact)-Fraction(m))
    for k in (n-1,n+1):
        if 0<=k<=0x7f7fffff:
            other=abs(abs(exact)-Fraction(value(k)))
            assert distance<=other
            if distance==other:assert n%2==0
    assert (result>0)==(exact>0) if result else bits(result)==0

def test_exact_rounding_edges():
    assert dot([1.,2.**-24],[1.,1.])==1.
    assert dot([1.,3*2.**-24],[1.,1.])==1.+2.**-22
    assert dot([-1.,-2.**-24],[1.,1.])==-1.
    assert bits(dot([2.**-149],[.5]))==0
    assert dot([3*2.**-149],[.5])==2*2.**-149
    assert dot([value(0x7f7fffff),value(0x7f7fffff),1.],[1.,-1.,1.])==1.
    assert bits(dot([-0.],[1.]))==0
    with pytest.raises(ContractError,match='overflow'):dot([value(0x7f7fffff)],[2.])
    with pytest.raises(ContractError,match='exact binary32'):dot([0.1],[1.])
    with pytest.raises(ContractError):dot([float('inf')],[1.])
    with pytest.raises(ContractError):dot([1.]*261,[1.]*261)
    with pytest.raises(ContractError):dot([],[])
    assert units(value(1))==1 and units(value(0x80000001))==-1

def test_random_exact_rounding_and_permutation():
    rng=random.Random(651)
    for _ in range(120):
        n=rng.randrange(1,261)
        def operand():
            return value(rng.randrange(0,0x50000000)|(rng.randrange(2)<<31))
        a=[operand() for _ in range(n)];b=[operand() for _ in range(n)]
        check_nearest(a,b)
        assert bits(dot(a,b))==bits(dot(a[::-1],b[::-1]))==bits(dot(b,a))
