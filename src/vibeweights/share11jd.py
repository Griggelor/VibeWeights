"""Estimate local participation from the outcomes of a receiver's own decisions."""
from dataclasses import dataclass
from math import sumprod
from threading import Lock

import numpy as np

from .ink11iy import ridge
from .judge11jc import credits
from .orient11ja import Snapshot
from .source11is import _accuracy, _cos, _mean
from .specialists11gh import UNIT, normalized, rounded, vector
from .transfer11gz import Decision

GRID = (0, 250, 500, 750, 1000)
WIDTH = 15
ARMS = ('acquired','external','quarter','half','three_quarters','own','validation','ja')


def mix(own, sources, share):
    if type(share) is not int or not 0 <= share <= 1000:
        raise ValueError('invalid local participation')
    if not any(sources):
        share = 1000
    return tuple(share*u+(1000-share)*v for u,v in zip(own,sources,strict=True))


def _unique(view):
    # Keep the original inventory in the caller for exact revocation, count copies once.
    unique = tuple(sorted(set(w for _,w in view.offers)))
    return Snapshot(view.own, tuple((str(i),row) for i,row in enumerate(unique)), view.examples)


def _directions(view, beta):
    clean = _unique(view)
    confidence = credits(clean.design(),beta)
    foreign = clean.combine(confidence,False)
    return normalized(clean.own), normalized(foreign), confidence, clean.combine(confidence)


class Trial:
    """Withhold new examples until their single, bound correctness signal arrives."""
    def __init__(self, view, beta):
        if type(view) is not Snapshot:
            raise ValueError('expected initial observations')
        self._view = view
        self._beta = beta
        self._own,self._other,_,_ = _directions(view,beta)
        self._pending = None
        self._lock = Lock()

    def ask(self,x):
        with self._lock:
            if self._pending is not None:
                raise RuntimeError('unresolved decision')
            self._view.predict(x)
            t = Decision(x,int(sumprod(self._own,x)<0))
            other = int(sumprod(self._other,x)<0) if any(self._other) else t.answer
            self._pending = t
            return t,other

    def close(self,ticket,correct):
        with self._lock:
            if self._pending is None or self._pending is not ticket:
                raise ValueError('unknown decision')
            event = ticket.observe(correct)
            self._view = Snapshot(self._view.own,self._view.offers,self._view.examples+(event,))
            self._pending = None

    def withdraw(self,key):
        with self._lock:
            if self._pending is not None:
                raise RuntimeError('unresolved decision')
            next_view = self._view.without(key)
            a,b,_,_ = _directions(next_view,self._beta)
            self._view = next_view
            self._own,self._other = a,b

    def snapshot(self):
        with self._lock:
            if self._pending is not None:
                raise RuntimeError('unresolved decision')
            return self._view


@dataclass(frozen=True,slots=True)
class Evidence:
    """Two predictions on held-out examples, then full-data local and donor refits."""
    own: tuple
    external: tuple
    features: tuple
    validation: int
    original: tuple

    def __post_init__(self):
        n = len(vector(self.own))
        vector(self.external,n)
        vector(self.original,n)
        vector(self.features,WIDTH)
        if (type(self.validation) is not int or self.validation not in GRID or not any(self.own)):
            raise ValueError('invalid validation state')

    def fraction(self,beta):
        estimate = rounded(sumprod(self.features,vector(beta,WIDTH)),UNIT)
        return min(1000,max(0,estimate)) if any(self.external) else 1000

    def candidates(self,beta):
        parts = (self.fraction(beta), *GRID, self.validation)
        return tuple(mix(self.own,self.external,k) for k in parts)+(self.original,)

    def signal(self,x):
        if not any(vector(x,len(self.own))):
            raise ValueError('empty probe')
        t = Decision(x,int(sumprod(self.own,x)<0))
        return t, (int(sumprod(self.external,x)<0) if any(self.external) else t.answer)


def assemble(old, held, beta):
    """The first prediction uses only old data. No held-out target affects that model."""
    if type(old) is not Snapshot or type(held) is not tuple or not held:
        raise ValueError('missing participation evidence')
    full = Snapshot(old.own,old.offers,old.examples+held)
    a,b,_,_ = _directions(old,beta)
    if not any(b):
        b = a
    scores = tuple(_accuracy(mix(a,b,k),held) for k in GRID)
    share = GRID[scores.index(max(scores))]
    fitted = Snapshot(ridge(full.examples),full.offers,full.examples)
    own,external,amounts,original = _directions(fitted,beta)
    quality = [abs(c) for c in amounts]
    effective = external if any(external) else own
    peer = rounded(_cos(own,effective),10)
    consensus = _mean([100 if (sumprod(a,x)<0)==(sumprod(b,x)<0) else -100 for x,_ in held])
    size = rounded(100*len(full.examples),len(full.examples)+16)
    prior = _accuracy(effective,full.examples)
    support = rounded(_mean(quality),10)
    spread = rounded(max(quality,default=0)-min(quality,default=0),10)
    advantage = scores[-1]-scores[0]
    features = (100,size,scores[0],scores[-1],consensus,peer,prior,support,spread,
                rounded(share,10),size*peer//100,advantage*size//100,peer*support//100,
                100//max(1,len(amounts)),prior*size//100)
    return Evidence(own,external,features,share,original)


def outcome(ticket,other,correct):
    if type(ticket) is not Decision or type(other) is not int or other not in (0,1):
        raise ValueError('invalid forecasts')
    ticket.observe(correct)
    return 1000*int(correct) if ticket.answer!=other else None


def fit(records):
    rows = []
    for features,signal in records:
        vector(features,WIDTH)
        if signal is not None:
            if type(signal) is not int or signal not in (0,1000):
                raise ValueError('invalid outcome')
            rows.append((features, signal))
    if not rows:
        raise ValueError('no informative conflicts')
    x,y = zip(*rows,strict=True)
    matrix = np.asarray(x,dtype=np.float64)
    gram = matrix.T @ matrix + 2000000*np.eye(WIDTH)
    params = np.linalg.solve(gram,matrix.T @ np.asarray(y,dtype=np.float64))
    return tuple(round(float(c)*UNIT) for c in params),len(rows)
