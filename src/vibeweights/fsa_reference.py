"""Bounded FP64 reference for functional drift. No model or source admission."""
import math
import numpy as np

def array(x,ndim):
    a=np.asarray(x,dtype=np.float64)
    if a.ndim!=ndim or not a.size or not np.isfinite(a).all():
        raise ValueError("finite nonempty reference array")
    return a

def logprob(x):
    z=array(x,1)
    z=z-z.max()
    return z-np.log(np.exp(z).sum())

def kl(parent,child):
    p,q=logprob(parent),logprob(child)
    if p.shape!=q.shape:raise ValueError("same vocabulary")
    return float(np.exp(p)@(p-q))

def conditional_gram(logits,jacobian):
    """J^T(diag(p)-pp^T)J without vocabulary-square allocation."""
    p=np.exp(logprob(logits));j=array(jacobian,2)
    if j.shape[0]!=len(p):raise ValueError("same vocabulary")
    c=j-p@j
    g=c.T@(p[:,None]*c)
    return (g+g.T)*.5

def empirical_gram(scores,weights=None):
    """Score outer product proxy, not exact conditional Fisher."""
    s=array(scores,2)
    w=np.ones(len(s)) if weights is None else array(weights,1)
    if len(w)!=len(s) or np.any(w<0) or not np.isfinite(w.sum()) or w.sum()<=0:
        raise ValueError("finite nonnegative observation weights")
    w=w/w.sum()
    g=s.T@(w[:,None]*s)
    return (g+g.T)*.5

def interactions(gram,directions):
    g=array(gram,2);d=array(directions,2)
    if g.shape!=(d.shape[1],d.shape[1]) or not np.allclose(g,g.T,atol=1e-12,rtol=1e-12):
        raise ValueError("symmetric matched Gram")
    if np.linalg.eigvalsh(g).min() < -1e-10*max(1.,np.linalg.norm(g,2)):
        raise ValueError("positive semidefinite Gram")
    cross=d@g@d.T
    individual=.5*np.diag(cross)
    total=.5*float(cross.sum())
    excess=float(np.triu(cross,1).sum())
    return dict(individual=individual,total=total,excess=excess,cross=cross)

def reversion(update,sensitivity,epsilon,*,mode="sensitivity",seed=0):
    """Longest ordered prefix under removed squared mass. Not knapsack."""
    d=array(update,1);f=array(sensitivity,1)
    if d.shape!=f.shape or np.any(f<0) or not math.isfinite(epsilon) or not 0<=epsilon<=1:
        raise ValueError("finite matched sensitivity and mass budget")
    # Normalize before squaring to avoid overflow/underflow in budget arithmetic.
    scale=float(np.max(np.abs(d)))
    if scale==0:
        return dict(candidate=d.copy(),removed=np.zeros_like(d),indices=[],fraction=0.,matched_scale=1.)
    mass=(d/scale)**2
    total=math.fsum(mass.tolist());budget=epsilon*total
    if mode=="sensitivity":order=np.lexsort((np.arange(len(d)),-f))
    elif mode=="saliency":
        order=np.lexsort((np.arange(len(d)),-(f/max(float(f.max()),1e-300))*mass))
    elif mode=="random":order=np.random.Generator(np.random.PCG64(seed)).permutation(len(d))
    else:raise ValueError("fixed comparison ordering")
    indices=[];used=0.
    for i in order.tolist():
        m=float(mass[i])
        if used+m>budget:break
        indices.append(i);used=math.fsum(mass[indices].tolist())
        if used>budget:
            indices.pop();used=math.fsum(mass[indices].tolist());break
    r=np.zeros_like(d);r[indices]=d[indices]
    frac=used/total
    return dict(candidate=d-r,removed=r,indices=indices,fraction=frac,matched_scale=1-math.sqrt(frac))
