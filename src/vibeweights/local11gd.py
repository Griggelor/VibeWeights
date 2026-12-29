"""Estimate local FT payoffs and uncertainty from paid observations only."""
from dataclasses import dataclass
from fractions import Fraction
import json

import numpy as np

from .assess11fa import encode, pin
from .meaning11ft import ACTIONS, features

WORDS = ('wartung', 'betrieb', 'diagnose', 'einsatz')
TIMES = ('heute', 'morgen')
PAIRS = tuple((w, t) for w in WORDS for t in TIMES)
ARMS = ('word', 'table', 'activity', 'blend', 'vote', 'weight', 'count', 'learned')
WIDTH = {'weight': 3, 'count': 5, 'learned': 19}
UNIT = 10**6
GRID = 1000


def pair(hint):
    if type(hint) is str:
        a, b = features(hint)
        if a in TIMES:
            a, b = b, a
        if a in WORDS and b in TIMES:
            return a, b
    raise ValueError('expected activity and time')


def observed(hint, action, reward):
    if type(action) is not str or action not in ACTIONS or type(reward) is not int or reward not in (0, 1, 3):
        raise ValueError('invalid FT observation')
    return *pair(hint), 1 if action == ACTIONS[0] else -1, reward


@dataclass(frozen=True)
class Sample:
    n: int
    weight: int
    gap: Fraction
    votes: int
    usable: int

    @classmethod
    def from_rows(cls, rows):
        def mean(sign):
            values = [x for s, x in rows if s == sign]
            return Fraction(sum(values), len(values) or 1)
        return cls(len(rows), sum(s*x for s, x in rows), mean(1)-mean(-1),
                   sum(s*(x-2) for s, x in rows if x), sum(x > 0 for _, x in rows))

    def evidence(self):
        # The dispersion of informative votes is 1 - mean**2.
        v = Fraction(self.votes, self.usable or 1)
        return (self.gap, self.votes, v, v*(1-v*v),
                Fraction(self.votes, 1+self.usable), Fraction(self.weight, 1+self.n))


def describe(lessons, hint):
    word, time = pair(hint)
    data = [observed(*lesson) for lesson in lessons]
    local = [(s, x) for w, _, s, x in data if w == word]
    same = [(s, x) for w, t, s, x in data if w == word and t == time]
    a, b = Sample.from_rows(local), Sample.from_rows(same)
    weight = a.weight
    # The first block uses only signed magnitude. The second adds n.
    inputs = (weight, (weight > 0)-(weight < 0), Fraction(weight, 1+abs(weight)),
              Fraction(weight, a.n or 1), Fraction(weight, 2+a.n),
              *a.evidence()[:-1], *b.evidence(), b.weight,
              Fraction(a.votes, 1+b.usable), Fraction(a.votes-b.votes, 1+b.usable))
    # Hand-designed comparator: one and three informative hits reveal
    # opposite directions. Back off to the whole activity on a tied pair.
    direction = b if b.votes else a
    controls = dict(word=weight+sum(s*x for _, t, s, x in data if t == time),
                    table=round(UNIT*(b.gap if b.n else a.gap)),
                    activity=round(UNIT*a.gap),
                    blend=round(UNIT*(b.n*b.gap+2*a.gap)/(b.n+2)),
                    vote=round(Fraction(3*UNIT*direction.votes, 2*(direction.usable or 1))))
    return [round(x*GRID) for x in inputs], controls, (a.n, b.n)


def fit(samples):
    """Learn two regressions per ablation with identical probe assignments.

    Each sample is a lesson prefix and an independent uniform-action probe.
    2*sign*(return-1.5) is unbiased for the difference in expected returns.
    The second target is +1 for frequent check and -1 for frequent release,
    observed only on a nonzero return. No labels for unobserved actions.
    """
    inputs, gain, direction = [], [], []
    for history, (hint, action, value) in samples:
        sign = observed(hint, action, value)[2]
        inputs.append(describe(history, hint)[0])
        gain.append(sign*(2*value-3))
        direction.append(sign*(value-2) if value else 0)
    if not any(direction):
        raise ValueError('no informative calibration observations')
    matrix = np.asarray(inputs, dtype=np.float64)/GRID
    targets = np.asarray([gain, direction], dtype=np.float64)
    model = {}
    for name, size in WIDTH.items():
        heads = []
        for i, target in enumerate(targets):
            mask = target != 0
            x = matrix[mask, :size]
            coef = np.linalg.solve(x.T@x + np.eye(size)*8, x.T@target[mask])
            heads.append([round(float(c)*UNIT) for c in coef])
        model[name] = heads
    return model


def forecast(lessons, hint, model):
    """Signed advantages and conditional probability of frequent check in ppm."""
    inputs, gains, support = describe(lessons, hint)
    if type(model) is not dict or model.keys() != WIDTH.keys():
        raise ValueError('invalid calibration')
    probabilities = {}
    for arm, k in WIDTH.items():
        heads = model[arm]
        if (type(heads) is not list or len(heads) != 2 or
                any(type(h) is not list or len(h) != k or
                    any(type(c) is not int for c in h) for h in heads)):
            raise ValueError('invalid coefficients')
        gain, direction = (sum(x*c for x, c in zip(inputs[:k], h, strict=True)) for h in heads)
        gains[arm] = min(3*UNIT, max(-3*UNIT, round(Fraction(gain, GRID))))
        p = round(Fraction(UNIT*GRID+direction, 2*GRID))
        probabilities[arm] = min(UNIT, max(0, p))
    return gains, probabilities, support


def scores(lessons, hint, model):
    """GE interface. Positive favors check, zero breaks ties toward check.

    The word control is the raw FT sum. Other values use millionths of
    expected gain, including a fixed 1.5 conversion for the vote control.
    """
    return forecast(lessons, hint, model)[0]


def predict(raw, expected, hints):
    """A closed eight-cell head, with neither teaching records nor their order."""
    if type(raw) is not bytes or pin(raw) != expected:
        raise ValueError('unconfirmed local head')
    cells = json.loads(raw)
    if (type(cells) is not list or len(cells) != len(PAIRS) or raw != encode(cells)
            or any(type(c) is not list or len(c) != 2 or type(c[0]) is not int or
                   type(c[1]) is not int or not 0 <= c[1] <= UNIT for c in cells)):
        raise ValueError('malformed head')
    result = []
    for hint in hints:
        score, probability = cells[PAIRS.index(pair(hint))]
        result.append([int(score < 0), probability])
    return result
