"""Structural hypotheses, response fingerprints and two transfer paths. No task labels."""
import itertools
import numpy as np
from numpy.polynomial.chebyshev import chebvander,chebval2d


def grid(n):
    v=np.cos((np.arange(n)+.5)*np.pi/n)
    return np.stack(np.meshgrid(v,v,indexing='ij'),axis=-1).reshape(-1,2)


def transform(n):
    v=grid(n)[::n,0]
    return np.linalg.inv(chebvander(v,n-1))


def evaluate(c,x):
    return chebval2d(*x.T,np.asarray(c))


def rmse(e):
    return float(np.sqrt(np.mean(np.square(e))))


def fingerprint(y):
    v=np.asarray(y,dtype=float).reshape(-1)
    if not len(v) or not np.isfinite(v).all():
        raise ValueError('invalid response')
    return v


def cosine(a,b):
    a,b=map(fingerprint,(a,b))
    return float(a@b/max(1.e-16,np.linalg.norm(a)*np.linalg.norm(b)))


class NeuronReader:
    """Learn a coefficient map over weight space from isolated calibration neurons.

    Only training evaluates those neurons. Reading a new network uses its paired
    incoming and outgoing weights. Hidden order and number of neurons are free.
    """
    def __init__(self,width=18,degree=16,bound=7.):
        self.width,self.n,self.bound=width,degree,bound
        x=grid(degree)
        v=grid(width)*bound
        self.decoder=[]
        for phase in (0,np.pi/2):
            h=np.sin(v@x.T+phase)
            # Supervised targets are polynomial coefficients on the input square.
            b=transform(degree)
            c=b@h.reshape(-1,degree,degree)@b.T
            a=transform(width)
            self.decoder.append((a@c.reshape(width,width,-1).transpose(2,0,1)@a.T).reshape(degree**2,-1))

    def read(self,w,out):
        if w.shape!=(len(out),3) or np.any(abs(w[:,:2])>self.bound) or not np.isfinite(w).all() or not np.isfinite(out).all():
            raise ValueError('outside learned weight domain')
        u,v=chebvander(w[:,:2]/self.bound,self.width-1).transpose(1,0,2)
        def feature(phase):
            return ((u.T*(phase*out))@v).ravel()
        return (self.decoder[0]@feature(np.cos(w[:,2]))+
                self.decoder[1]@feature(np.sin(w[:,2]))).reshape(self.n,self.n)


def discover(tensors,points,responses):
    """Infer paired inputs, outputs, activation and the signed raw input convention."""
    probes=fingerprint(responses)
    candidates=[]
    for a,b in itertools.permutations(tensors,2):
        if a.ndim!=2 or b.ndim!=1:
            continue
        for w in (a,a.T):
            if w.shape!=(len(b),3) or not np.isfinite(w).all() or not np.isfinite(b).all():
                continue
            for order in ((0,1),(1,0)):
                for signs in itertools.product((-1,1),repeat=2):
                    for factor in (1.,np.pi,1/np.pi):
                        aligned=w.copy()
                        aligned[:,:2]=w[:,order]*signs*factor
                        z=points@aligned[:,:2].T+aligned[:,2]
                        for name,act in [('sin',np.sin),('tanh',np.tanh),('relu',lambda t:np.maximum(t,0))]:
                            err=rmse(act(z)@b-probes)
                            if err<1.e-7:
                                candidates.append((name,aligned,b,order,signs,factor))
    # Global symmetries can be indistinguishable. Decline to guess.
    if len(candidates)!=1:
        return None
    return candidates[0]


def from_behavior(ask,n):
    v=fingerprint(ask(grid(n)))
    a=transform(n)
    return a@v.reshape(n,n)@a.T


def choose(trials,check,truth,threshold=.03):
    valid=[]
    for path,c,queries in trials:
        e=rmse(evaluate(c,check)-truth)
        if np.isfinite(e) and e<threshold:
            valid.append((e+1.e-6*(queries+c.size),path,c,e))
    return min(valid,key=lambda z:z[0]) if valid else None
