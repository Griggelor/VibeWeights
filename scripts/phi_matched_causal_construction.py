"""Prospective class-consistent construction and equal-budget calibration.
Saved-feature numerical kernel only. Never executes a model or selects on transfer.
"""
import math
import numpy as np
import audit_phi_bf16_cap_repair as cap

PHYSICAL=.125
CONSTRUCTION=.5*PHYSICAL
RIDGE_REL=.001
MATCH_TOL=1e-4
MATCH_ITERS=32
DESIGNS=('same-family','mixed-family')
ARMS=('a','b','a-control','b-control')
KEYS=tuple((a,d) for a in ARMS for d in DESIGNS)
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def norm(a): return float(np.linalg.norm(np.asarray(a,dtype=np.float64).ravel()))
def check_features(H,h):
    require(H.ndim==h.ndim==2 and len(H)==len(h)>0 and H.shape[1]>0 and h.shape[1]>0
            and H.dtype==h.dtype==np.float32 and np.isfinite(H).all() and np.isfinite(h).all()
            and np.array_equal(cap.bf(h),h),'finite FP32 features and native BF16 state')
def classes(H,h,g,eligible,prefixes):
    check_features(H,h)
    require(g.shape==h.shape and np.isfinite(g).all() and eligible.shape==(len(h),)
            and eligible.dtype==np.bool_ and len(prefixes)==len(h)
            and all(isinstance(k,tuple) and len(k)>0 and all(type(t) is int and t>=0 for t in k) for k in prefixes),
            'finite gradient and exact causal-prefix ABI')
    by_prefix={}; by_feature={}
    for i,k in enumerate(prefixes):
        by_prefix.setdefault(k,[]).append(i);by_feature.setdefault(H[i].tobytes(),[]).append(i)
    require({tuple(x) for x in by_prefix.values()}=={tuple(x) for x in by_feature.values()},
            'prefix/feature partition mismatch; no silent target repair')
    groups=list(by_prefix.values())
    require(all(all(np.array_equal(h[i],h[idx[0]]) and eligible[i]==eligible[idx[0]] for i in idx)
                for idx in groups),'shared class native state and eligibility must be exact')
    return groups
def construct(H,h,g,eligible,prefixes):
    groups=classes(H,h,g,eligible,prefixes)
    requested=np.zeros(h.shape,dtype=np.float32)
    for idx in groups:
        if not eligible[idx[0]]:continue
        direction=-g[idx].astype(np.float64).mean(axis=0)
        n=norm(direction)
        if n>0:
            requested[idx]=(direction*(CONSTRUCTION*norm(h[idx[0]])/n)).astype(np.float32)
    require(np.any(requested) and not np.any(requested[~eligible]),'nonzero prompt-only class target')
    repaired,q,_,_=cap.repair(h,requested)
    require(not np.any(repaired[~eligible]) and np.array_equal(q[~eligible],h[~eligible]),'excluded target remains zero')
    goal=q.astype(np.float64)-h.astype(np.float64)
    require(norm(goal)>0 and all(all(np.array_equal(goal[i],goal[idx[0]]) for i in idx) for idx in groups),
            'exact class-constant realized target')
    # Compress repeated states without changing the multiplicity-weighted ridge objective.
    ids=[idx[0] for idx in groups]; m=np.sqrt(np.array([len(idx) for idx in groups],dtype=np.float64))[:,None]
    X=H[ids].astype(np.float64)*m; Y=goal[ids]*m
    ridge=RIDGE_REL*float(np.sum(H.astype(np.float64)**2)/len(H))
    require(math.isfinite(ridge) and ridge>0,'nondegenerate fixed ridge')
    w=(X.T@np.linalg.solve(X@X.T+ridge*np.eye(len(X)),Y)).T.astype(np.float32)
    require(np.isfinite(w).all() and norm(w)>0,'finite nonzero fitted projection')
    err=norm(H.astype(np.float64)@w.astype(np.float64).T-goal)/norm(goal)
    return w,dict(classes=len(groups),rows=len(H),excluded=int((~eligible).sum()),ridge=ridge,
                  target_norm=norm(goal),relative_projection_error=err,weight_norm=norm(w))
def realized(H,h,w,scale=1.):
    check_features(H,h)
    require(w.shape==(h.shape[1],H.shape[1]) and w.dtype==np.float32 and np.isfinite(w).all()
            and math.isfinite(scale) and 0<=scale<=1,'finite projection and shrink-only scale')
    scaled=(w.astype(np.float64)*scale).astype(np.float32)
    p=(H.astype(np.float64)@scaled.astype(np.float64).T).astype(np.float32)
    require(np.isfinite(p).all(),'finite FP32 projection')
    lim=PHYSICAL*np.linalg.norm(h.astype(np.float64),axis=-1,keepdims=True)
    s=np.minimum(1.,lim/np.maximum(np.linalg.norm(p.astype(np.float64),axis=-1,keepdims=True),1e-12))
    d=(p.astype(np.float64)*s).astype(np.float32)
    _,q,_,_=cap.repair(h,d)
    require(cap.feasible(h,q).all(),'unchanged physical cap after BF16')
    return scaled,norm(q.astype(np.float64)-h.astype(np.float64))
def equalize(H,h,weights):
    """Match all eight worlds/designs on the same saved prompt-only calibration rows.
    Geometry-only budget: minimum unscaled realized displacement. No loss selection.
    Bisection is a deterministic feasible search, not a monotonicity/optimality claim.
    """
    require(set(weights)==set(KEYS),'complete fixed candidate grid')
    before={k:realized(H,h,weights[k])[1] for k in KEYS}
    budget=min(before.values());require(math.isfinite(budget) and budget>0,'positive common realized budget')
    out={}; receipts={}
    for k in KEYS:
        w=weights[k]
        if before[k]==budget:
            scale=1.
        else:
            lo,hi=0.,1.
            for _ in range(MATCH_ITERS):
                mid=(lo+hi)*.5
                if realized(H,h,w,mid)[1]<=budget:lo=mid
                else:hi=mid
            scale=lo
        W,n=realized(H,h,w,scale)
        require(n<=budget and (budget-n)/budget<=MATCH_TOL,'BF16 calibration budget cannot be matched; fail closed')
        out[k]=W
        receipts[k]=dict(before_norm=before[k],norm=n,scale=scale,relative_undershoot=(budget-n)/budget)
    return out,dict(budget=budget,iterations=MATCH_ITERS,tolerance=MATCH_TOL,receipts=receipts,
                    physical_fraction=PHYSICAL,native_execution=False,surrogate_only=True)
