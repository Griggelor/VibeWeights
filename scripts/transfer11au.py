"""Out-of-workshop compositions, with the structure supplied but no solved examples."""
import numpy as np


def transfer(math,seed):
    rng=np.random.default_rng([seed,3337])
    a,b,c,d=x=rng.integers(1,36,size=(4,512)).astype(float)
    one=np.ones(len(a))
    # Each second cue receives the first prediction as an input.
    tasks=[
        ('route_energy','7-8.0','physik.0',(a,b,c,d),lambda v:(c,v,one,one),.5*c*(a/b)**2),
        ('field_price','3-4.0','5-6.1',(a,b,c,d),lambda v:(v,c,one,one),a*b*c/100),
        ('matrix_cost','mathematik.1','informatik.2',(a,b,c,d),lambda v:(v,b,c,one),(a+d)*b*c),
        ('slope_motion','oberstufe.0','physik.1',(a,b,c,d),lambda v:(c,v,one,one),c*(2*a*d+b)),
        ('revenue_share','volkswirtschaft.2','5-6.1',(a+b*d,b,c,d),lambda v:(v,c,one,one),a*d*c/100)]
    result={}
    for name,k,l,data,join,y in tasks:
        first=math.predict(k,np.column_stack(data))
        if not np.isfinite(first).all():
            result[name]=0
            continue
        pred=math.predict(l,np.column_stack(join(first)))
        result[name]=int(np.isclose(pred,y,atol=1.e-5,rtol=1.e-6).sum())
    return result
