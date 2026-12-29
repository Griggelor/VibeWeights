"""Estimate the gain from changing a local choice to the combined one."""
from dataclasses import dataclass

import numpy as np

from .fused11gm import Head, fuse
from .specialists11gh import Expert, Team, normalized, rounded, UNIT

WIDTH = 10
SCALE = 100
ROUTE = 'joint'


def _ints(x,n):
    return type(x) is tuple and len(x)==n and all(type(v) is int for v in x)


def expert(source,origin,vector):
    return Expert.build(source,origin,{ROUTE:vector})


def project(values,words):
    """Materialize one independent coordinate per query, no routing at inference."""
    words = tuple(words)
    if any(type(w) is not str for w in words) or len(set(words))!=len(words):
        raise ValueError('invalid or duplicate activity')
    return Head.build({w:(v,) for w,v in zip(words,values,strict=True)})


@dataclass(frozen=True,slots=True)
class Receiver:
    words: tuple
    counts: tuple
    team: Team

    def __post_init__(self):
        if (type(self.team) is not Team or type(self.words) is not tuple or not self.words
                or any(type(w) is not str or not w or w.strip()!=w or not w.isprintable()
                       for w in self.words) or len(set(self.words))!=len(self.words)
                or not _ints(self.counts,len(self.words)) or min(self.counts)<0):
            raise ValueError('invalid activity layout')
        for member in (self.team.local,*self.team.experts):
            if (len(member.weights)!=1 or member.weights[0][0]!=ROUTE
                    or len(member.weights[0][1])!=len(self.words)):
                raise ValueError('unexpected coefficient layout')

    def views(self):
        own = fuse(self.team.local).weights[0][1]
        shared = fuse(self.team).weights[0][1]
        # Average replicas within their origin, with one vote per origin.
        families = {}
        for e,v,_ in self.team.routes(ROUTE):
            families.setdefault(e.origin,[]).append(normalized(v))
        donors = [tuple(rounded(sum(col),len(rows)) for col in zip(*rows,strict=True))
                  for rows in families.values()]
        total = tuple(sum(v[i] for v in donors) for i in range(len(own)))
        equal = tuple(v+x for v,x in zip(total,normalized(own),strict=True))
        return own,shared,total,equal

    def inputs(self):
        if not self.team.routes(ROUTE):
            return
        own,shared,total,_ = self.views()
        for i,(v,b,d,n) in enumerate(zip(own,shared,total,self.counts,strict=True)):
            if (v<0)==(b<0):
                continue
            # Expected visible return of the combined answer minus the local
            # answer. Calibration examples are needed only on disagreement.
            sign = 1 if b>=0 else -1
            related = sum(int((x<0)==(y<0))*2-1 for k,(x,y) in enumerate(zip(own,total,strict=True))
                          if k!=i and x and y)
            yield i,(SCALE, min(n,10)*20, SCALE*int(n==0), rounded(SCALE*abs(v),UNIT),
                     rounded(SCALE*abs(b),UNIT),rounded(SCALE*sign*d,UNIT),25*related,
                     SCALE*int(v==0),SCALE*int(b==0),rounded(sign*d*related*25,UNIT))

    def select(self,weights):
        if not _ints(weights,WIDTH):
            raise ValueError('invalid selector')
        own,shared,_,_ = self.views()
        selected = list(own)
        imported = []
        for i,x in self.inputs():
            if sum(v*u for v,u in zip(x,weights,strict=True))>0:
                selected[i] = shared[i]
                imported.append(i)
        return project(selected,self.words),tuple(imported)


def fit(samples):
    """Randomized paid action. Subtracting a constant reduces variance."""
    rows,labels = [],[]
    for features,followed,visible in samples:
        if (not _ints(features,WIDTH) or type(followed) is not bool
                or type(visible) is not int or not 0<=visible<=5):
            raise ValueError('invalid random-action outcome')
        rows.append(features)
        labels.append((1 if followed else -1)*(2*visible-2))
    if not rows:
        raise ValueError('no disagreement')
    x = np.asarray(rows,dtype=np.float64)/SCALE
    beta = np.linalg.solve(x.T@x+8*np.eye(WIDTH),x.T@np.asarray(labels))
    return tuple(round(UNIT*float(v)) for v in beta)
