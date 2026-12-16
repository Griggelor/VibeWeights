"""Exact integer Gram construction for binary32 local feature material."""
from fractions import Fraction
from .social_canonical_ridge_reference import _fit,MAX_ROWS,MAX_WIDTH
from .social_canonical_ridge_integer import solve_integer

def dyadic_gram(rows):
    if not 1<=len(rows)<=MAX_ROWS or not 1<=len(rows[0])<=MAX_WIDTH:
        raise ValueError("bounded exact Gram matrix")
    width=len(rows[0]);scale=1
    for row in rows:
        if len(row)!=width:raise ValueError("matched feature width")
        for v in row:
            if not isinstance(v,Fraction) or v.denominator&(v.denominator-1):
                raise ValueError("exact dyadic feature required")
            scale=max(scale,v.denominator)
    # All reduced denominators are powers of two, so the largest is
    # their LCM. No rounding even for subnormal binary32 values.
    a=[[v.numerator*(scale//v.denominator) for v in row] for row in rows]
    n=len(a);d=scale*scale
    g=[[Fraction(0)]*n for _ in range(n)]
    for i,x in enumerate(a):
        for j in range(i+1):
            v=Fraction(sum(u*w for u,w in zip(x,a[j],strict=True)),d)
            g[i][j]=g[j][i]=v
    return g

def fit_dyadic(current,history):
    return _fit(current,history,solve_integer,dyadic_gram)
