"""Numerical actual-forward route metrics; no semantic score."""
import numpy as np


def route_metrics(base,factor,merged):
    b,f,m=[np.asarray(x,dtype=np.float64) for x in (base,factor,merged)]
    if b.ndim!=1 or not b.size or f.shape!=b.shape or m.shape!=b.shape:
        raise ValueError("matched nonempty vectors required")
    if not all(np.isfinite(x).all() for x in (b,f,m)):
        raise ValueError("finite actual outputs required")
    df,dm=f-b,m-b
    nf,nm,nd=(float(np.linalg.norm(x)) for x in (df,dm,dm-df))
    return dict(elements=int(b.size),factor_delta_norm=nf,merged_delta_norm=nm,
                route_difference_norm=nd,merged_vs_factor_delta_relative=nd/nf if nf else None,
                delta_cosine=float(np.dot(df,dm)/(nf*nm)) if nf and nm else None,
                factor_changed=int(np.count_nonzero(df)),merged_changed=int(np.count_nonzero(dm)),
                route_mismatch=int(np.count_nonzero(f!=m)),
                parent_argmax=int(np.argmax(b)),factor_argmax=int(np.argmax(f)),merged_argmax=int(np.argmax(m)))
