"""Exact fraction-free dual solve for the canonical local ridge reference.

Same rational equations and rounding as original; no BLAS, weight tolerance,
approximate fallback, legacy replay substitution, or runtime adoption.
"""
from fractions import Fraction
from math import lcm
from .social_canonical_ridge_reference import _fit,MAX_ROWS

def solve_integer(gram,target):
    n=len(gram)
    if not 1<=n<=MAX_ROWS or len(target)!=n or any(len(row)!=n for row in gram):
        raise ValueError("bounded exact Gram system")
    # Positive common denominator across the augmented matrix preserves
    # symmetry and the positive principal pivots of the SPD input.
    denom=1
    rows=[list(map(Fraction,row))+[Fraction(y)] for row,y in zip(gram,target,strict=True)]
    for row in rows:
        for x in row:denom=lcm(denom,x.denominator)
    a=[[x.numerator*(denom//x.denominator) for x in row] for row in rows]
    previous=1
    for k in range(n-1):
        pivot=a[k][k]
        if pivot<=0:raise ValueError("nonpositive integer pivot")
        for i in range(k+1,n):
            v=a[i][k]
            for j in range(k+1,n+1):
                q,r=divmod(a[i][j]*pivot-v*a[k][j],previous)
                if r:raise ArithmeticError("nonexact fraction-free division")
                a[i][j]=q
            a[i][k]=0
        previous=pivot
    if a[-1][-2]<=0:raise ValueError("nonpositive final integer pivot")
    result=[Fraction(0)]*n
    for i in range(n-1,-1,-1):
        result[i]=(a[i][-1]-sum((a[i][j]*result[j] for j in range(i+1,n)),Fraction(0)))/a[i][i]
    # Exact residual is independently checked for every solve.
    if any(sum((v*x for v,x in zip(row,result,strict=True)),Fraction(0))!=y
           for row,y in zip(gram,target,strict=True)):
        raise ArithmeticError("nonzero exact rational residual")
    return result

def fit_integer(current,history):
    return _fit(current,history,solve_integer)
