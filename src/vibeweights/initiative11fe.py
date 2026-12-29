"""Estimate the gain from checking an unreported answer. Host supplies prior use only."""
from dataclasses import dataclass
from math import isfinite

import numpy as np

from .assess11fa import Case


@dataclass(frozen=True, slots=True)
class Opportunity:
    # Transport through FA as an unanswered review. Never a real complaint.
    case: Case
    demand: int
    revision: int

    def __post_init__(self):
        if (type(self.case) is not Case or self.case.status != 'pending' or self.case.same_origin
                or type(self.demand) is not int or self.demand < 0
                or self.case.uses != max(1, self.demand)
                or type(self.revision) is not int or self.revision < 0
                or not self.revision and self.case.previous):
            raise ValueError('invalid proactive review')

    def features(self):
        c = self.case
        return (1., float(c.previous < 0), float(c.previous > 0), float(self.revision > 1),
                c.original_value, c.other_value, c.age/(1+c.age), self.demand/(1+self.demand),
                c.previous*c.original_value, c.previous*self.demand/(1+self.demand))


@dataclass(frozen=True, slots=True)
class Initiative:
    weights: tuple

    def __post_init__(self):
        if (type(self.weights) is not tuple or len(self.weights)!=10
                or any(type(v) is not float or not isfinite(v) for v in self.weights)
                or not isfinite(sum(4*abs(v) for v in self.weights))):
            raise ValueError('invalid initiative')

    @classmethod
    def fit(cls, observations):
        batch = []
        for option, gain in observations:
            if type(option) is not Opportunity or type(gain) is not int or gain not in (-1, 0, 4):
                raise ValueError('invalid realized gain')
            batch.append((option.features(), gain))
        if not batch:
            raise ValueError('no checks')
        features, gains = zip(*batch)
        x = np.asarray(features, dtype=np.float64)
        w = np.linalg.solve(x.T@x + np.eye(x.shape[1]), x.T@np.asarray(gains))
        return cls(tuple(round(float(v), 9) for v in w))

    def benefit(self, option):
        net = sum(a*b for a,b in zip(self.weights, option.features(), strict=True))
        return max(-1., min(4., net)) * (1+option.demand)

    def choose(self, options, remaining, *, excluded):
        if (type(remaining) is not int or remaining<0 or type(options) is not tuple
                or type(excluded) is not frozenset or any(type(o) is not Opportunity for o in options)
                or len({o.case.key for o in options})!=len(options)):
            raise ValueError('invalid pool or budget')
        ranked = [(self.benefit(o), o) for o in options if o.case.key not in excluded]
        ranked.sort(key=lambda pair:(-pair[0], pair[1].case.key))
        return tuple(o for gain,o in ranked[:remaining] if gain>0)
