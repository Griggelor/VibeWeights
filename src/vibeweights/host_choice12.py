"""PT12C/D. Learn which answers to keep, not a hardwired ranking of hosts."""
from dataclasses import dataclass
import math
import numpy as np

DOMAINS = ('capital','symbol','german')
METHODS = ('keep','overwrite','fill','gap','rate','output','shift','latent')


@dataclass(frozen=True)
class Offer:
    domain: str
    subject: str
    answer: str
    gaps: tuple
    stopped: bool
    features: tuple

    def __post_init__(self):
        if (self.domain not in DOMAINS or not isinstance(self.subject,str) or not self.subject
                or not isinstance(self.answer,str) or type(self.stopped)!=bool
                or type(self.gaps)!=tuple or not 1<=len(self.gaps)<=8
                or any(type(g) not in (int,float) or g<0 or not math.isfinite(g) for g in self.gaps)
                or type(self.features)!=tuple or len(self.features)!=192
                or any(type(i)!=int or abs(i)>127 for i in self.features)):
            raise ValueError('invalid host observation')

    @property
    def key(self):
        return self.domain,self.subject

    def inputs(self,latent):
        g = self.gaps
        vals = [1,*(int(self.domain==k) for k in DOMAINS),
                *(v/(1+v) for v in (g[0],min(g),sum(g)/len(g))),int(self.stopped)]
        if latent:
            sites = np.array(self.features,dtype=float).reshape(2,96)
            norms = np.linalg.norm(sites,axis=1,keepdims=True)
            if np.any(norms==0):
                raise ValueError('empty layer')
            vals.extend((sites/norms).ravel())
        return np.array(vals)


def fit(audits,latent):
    # All coefficients are regularized, including the intercept.
    if not audits or any(type(v)!=bool for v in audits.values()):
        raise ValueError('need binary feedback')
    ordered = sorted(audits,key=lambda o:o.key)
    if len(set(o.key for o in ordered))!=len(ordered):
        raise ValueError('ambiguous audit')
    x = np.stack([o.inputs(latent) for o in ordered])
    y = [1. if audits[o] else -1. for o in ordered]
    return x.T @ np.linalg.solve(x@x.T+np.eye(len(x)),y)


def probe(pool,feedback,n,latent=True,active=False):
    """No assessment labels except for the exact question issued on each call."""
    if type(n)!=int or n<3 or len(set(o.key for o in pool))!=len(pool):
        raise ValueError('bad probe budget or overlapping questions')
    queues = {d:[o for o in pool if o.domain==d] for d in DOMAINS}
    if any(len(q)<n for q in queues.values()):
        raise ValueError('insufficient probes')
    audits = {}
    for step in range(n):
        for d in DOMAINS:
            queue = queues[d]
            if active and step>=3:
                weights = fit(audits,latent)
                pick = min(queue,key=lambda o:abs(o.inputs(latent) @ weights))
            else:
                pick = queue[0]
            queue.remove(pick)
            value = feedback(pick)
            if type(value)!=bool:
                raise ValueError('nonbinary judgment')
            audits[pick] = value
    return audits


def assess(method,audits,offers):
    if method not in METHODS:
        raise ValueError('unknown admission method')
    if method in ('output','latent','shift'):
        latent = method!='output'
        w = fit(audits,latent)
        return {o.key:float(o.inputs(latent) @ w) for o in offers}
    if method=='rate':
        rates = {}
        for d in DOMAINS:
            labels = [v for k,v in audits.items() if k.domain==d]
            if not labels:
                raise ValueError('no audit for domain')
            rates[d] = 2*sum(labels)/len(labels)-1
        return {o.key:rates[o.domain] for o in offers}
    return {o.key:o.gaps[0] for o in offers}


def choose(method,old,old_score,new,new_score):
    if method not in METHODS or not all(math.isfinite(x) for x in (old_score,new_score)):
        raise ValueError('invalid decision')
    if method=='keep' or not new or old==new:
        return old
    if method=='overwrite' or method=='fill' and not old:
        return new
    if method=='fill':
        return old
    if method=='gap' and not old:
        return new
    return new if new_score>max(0.,old_score if old else 0.) else old
