"""Bounded retrospective calibration coverage diagnostics, no held selection."""
import numpy as np
from .fsa_reference import array

def coverage(calibration,validation):
    c=array(calibration,3);v=array(validation,3)
    if c.shape[1]!=c.shape[2] or c.shape[1:]!=v.shape[1:] or c.shape[1]>32:raise ValueError("matched small Gram matrices")
    for g in np.concatenate((c,v)):
        if not np.allclose(g,g.T,atol=1e-14,rtol=1e-12) or np.linalg.eigvalsh(g).min() < -1e-12*max(float(np.linalg.norm(g,2)),1e-30):
            raise ValueError("symmetric PSD Gram")
    mean=c.mean(axis=0);total=c.sum(axis=0)
    # Sum dominates each observed PSD calibration Gram, NOT unseen contexts.
    iso=np.eye(c.shape[1])*max(float(np.linalg.eigvalsh(g).max()) for g in c)
    out={}
    for name,g in (("mean",mean),("sum",total),("isotropic",iso)):
        margins=[float(np.linalg.eigvalsh(g-h).min()) for h in v]
        tol=1e-12*max(float(np.linalg.norm(g,2)),max(float(np.linalg.norm(h,2)) for h in v),1e-30)
        out[name]=dict(gram=g.tolist(),validation_margins=margins,validation_dominated=sum(x>=-tol for x in margins))
    return out

def quadratic(gram,c):
    return float(.5*c@gram@c)
