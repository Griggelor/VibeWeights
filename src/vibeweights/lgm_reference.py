"""Synthetic FP64 local update reference; no model fit or admission."""
import numpy as np
from .fsa_reference import array

def solve(design,target,lam,mu=0.,gram=None):
    a,b=array(design,2),array(target,1)
    if len(b)!=len(a) or not np.isfinite(lam) or lam<=0 or not np.isfinite(mu) or mu<0:
        raise ValueError("matched target and positive ridge")
    n=a.shape[1]
    if n>256:raise ValueError("bounded reference basis")
    if gram is None:
        if mu:raise ValueError("Fisher required")
        g=np.zeros((n,n))
    else:
        g=array(gram,2)
        if g.shape!=(n,n) or not np.allclose(g,g.T,rtol=1e-12,atol=1e-12):raise ValueError("symmetric matched Gram")
        g=(g+g.T)*.5
    e,v=np.linalg.eigh(g)
    if e.min() < -1e-12*max(1.,np.max(np.abs(e))):raise ValueError("PSD Gram required")
    e=np.maximum(e,0.)
    root=np.sqrt(e)[:,None]*v.T
    # Augmented least squares avoids squaring the condition number.
    x=np.vstack((a,np.sqrt(lam)*np.eye(n),np.sqrt(mu)*root))
    y=np.concatenate((b,np.zeros(2*n)))
    if not np.isfinite(x).all():raise ValueError("finite augmented system")
    c,_,rank,s=np.linalg.lstsq(x,y,rcond=None)
    if rank!=n or not np.isfinite(c).all():raise ValueError("numerically unresolved system")
    residual=a@c-b
    drift=float(np.linalg.norm(root@c)**2)
    fit=float(residual@residual);ridge=float(lam*(c@c))
    objective=fit+ridge+mu*drift
    stationarity=float(np.linalg.norm(x.T@(x@c-y)))
    condition=float(s[0]/s[-1])
    if not np.isfinite([objective,stationarity,condition,drift]).all():raise ValueError("nonfinite diagnostics")
    return dict(coefficients=c,fit=fit,ridge=ridge,fisher=drift,objective=objective,stationarity=stationarity,condition=condition)

def displacement(basis,coefficients):
    d,c=array(basis,2),array(coefficients,1)
    if d.shape[1]!=len(c):raise ValueError("matched material basis")
    out=d@c
    if not np.isfinite(out).all():raise ValueError("finite displacement")
    return out
