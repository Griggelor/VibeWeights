"""Predict a difference between two prepared allocations without buying both."""
from dataclasses import dataclass
from math import isfinite

import numpy as np

from .assess11fa import PRICE, _check
from .initiative11fe import Opportunity


def describe(cases, options, joint, split):
    """Offer and plan summaries available before any answer to the new budget."""
    if type(options) is not tuple or any(type(o) is not Opportunity for o in options):
        raise ValueError('invalid opportunities')
    pool = cases + tuple(o.case for o in options)
    _check(pool,0)
    n = len(cases)
    active = [c for c in cases if c.status!='withdrawn']
    def summary(actions):
        if (type(actions) is not tuple or len(actions)!=len(pool)
                or any(type(a) is not str or a not in PRICE for a in actions)):
            raise ValueError('invalid plan')
        for c,a in zip(pool,actions,strict=True):
            if (a=='check' and c.same_origin or a!='keep' and c.status=='withdrawn'):
                raise ValueError('unavailable verdict')
        if any(a not in ('keep','check') for a in actions[n:]):
            raise ValueError('invalid initiative')
        return (sum(PRICE[a] for a in actions), actions[n:].count('check'),
                actions[:n].count('teach'), actions[:n].count('hold'),
                sum(o.demand for o,a in zip(options,actions[n:],strict=True) if a=='check'),
                sum(c.uses for c,a in zip(cases,actions[:n],strict=True) if PRICE[a]))
    delta = tuple(a-b for a,b in zip(summary(joint),summary(split),strict=True))
    return (1.,len(active),sum(c.same_origin for c in active),sum(c.previous<0 for c in active),
            sum(c.uses for c in active),sum(o.case.previous<0 for o in options),
            sum(o.demand for o in options if o.case.previous<0),
            sum(c.other_value for c in active),sum(a!=b for a,b in zip(joint,split,strict=True)),
            *delta)


@dataclass(frozen=True, slots=True)
class Strategy:
    # Each row predicts a change in the count of correct or wrong uses.
    right: tuple
    wrong: tuple

    def __post_init__(self):
        if any(type(w) is not tuple or len(w)!=15 or any(type(x) is not float or not isfinite(x)
                for x in w) for w in (self.right,self.wrong)):
            raise ValueError('invalid policy weights')

    @classmethod
    def fit(cls, examples):
        if not examples:
            raise ValueError('missing comparisons')
        x, y = zip(*examples)
        x,y = np.array(x,dtype=float),np.array(y,dtype=float)
        if x.shape!=(len(x),15) or y.shape!=(len(x),2) or not np.isfinite(x).all() or not np.isfinite(y).all():
            raise ValueError('invalid calibration')
        w = np.linalg.solve(x.T@x + np.eye(15), x.T@y)
        return cls(*(tuple(round(float(v),9) for v in column) for column in w.T))

    def choose(self, features, error_cost):
        if (type(error_cost) not in (int,float) or not isfinite(error_cost) or error_cost<0
                or type(features) is not tuple or len(features)!=15
                or any(type(x) not in (int,float) or not isfinite(x) for x in features)):
            raise ValueError('invalid comparison')
        delta = sum(x*(r-error_cost*w) for x,r,w in zip(features,self.right,self.wrong,strict=True))
        if not isfinite(delta):
            raise ValueError('invalid difference')
        return 'joint' if delta>0 else 'split'
