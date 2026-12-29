"""Allocate review work as demand becomes visible, without inspecting future users."""
from dataclasses import dataclass
from math import exp, fsum, isfinite, log

import numpy as np

from .assess11fa import ACTIONS, PRICE, encode, pin
from .shared11ff import Offer, notice
from .tensor11cn import parse_json
from .traffic11et import _extend, _log_evidence


def _fit(rows):
    if not rows:
        raise ValueError('no observations')
    x, y = zip(*rows)
    x = np.asarray(x, dtype=float)
    # Keep the intercept free. A constant event rate stays constant.
    penalty = np.eye(x.shape[1])
    penalty[0, 0] = 0.
    weights = np.linalg.solve(x.T @ x + penalty, x.T @ np.asarray(y))
    return tuple(round(float(v), 9) for v in weights)


@dataclass(frozen=True, slots=True)
class Rates:
    available: tuple
    correct: tuple

    def __post_init__(self):
        if (type(self.available) is not tuple or type(self.correct) is not tuple
                or not self.available or len(self.available) != len(self.correct)
                or any(type(v) is not float or not isfinite(8*v)
                       for v in self.available + self.correct)):
            raise ValueError('invalid rate model')

    @classmethod
    def fit(cls, examples):
        # A missing answer is not evidence that a returned answer was wrong.
        observed, answered = [], []
        for x, y in examples:
            if type(y) is not int or y not in (-4, 0, 1):
                raise ValueError('invalid observed utility')
            observed.append((x, int(y != 0)))
            if y:
                answered.append((x, int(y > 0)))
        return cls(_fit(observed), _fit(answered))

    def predict(self, x):
        def rate(w):
            value = fsum(a*b for a, b in zip(w, x, strict=True))
            if not isfinite(value):
                raise ValueError('nonfinite rate')
            return min(1., max(0., value))
        return rate(self.available), rate(self.correct)

    def value(self, x):
        p, q = self.predict(x)
        return p * (5*q - 4)


@dataclass(frozen=True, slots=True)
class Factors:
    reviews: tuple
    suppressed: Rates

    def __post_init__(self):
        if (type(self.reviews) is not tuple or len(self.reviews) != len(ACTIONS)
                or any(type(r) is not Rates or len(r.correct) != 12 for r in self.reviews)
                or type(self.suppressed) is not Rates or len(self.suppressed.correct) != 10):
            raise ValueError('wrong feature space')

    @classmethod
    def fit(cls, reviews, own):
        samples = {a: [] for a in ACTIONS}
        for c, a, value in reviews:
            samples[a].append((c.features(), value))
        # FE observes whether the earlier answer disappears and, only then,
        # its lost utility. No inspection of unchanged proactive answers.
        return cls(tuple(Rates.fit(rows) for rows in samples.values()),
                   Rates.fit((o.features(), -gain) for o, gain in own))

    def offers(self, cases, options):
        result = []
        for c in cases:
            if c.status == 'withdrawn':
                result.append(Offer(c, 'keep', ()))
                continue
            values = {a:r.value(c.features()) for a, r in zip(ACTIONS, self.reviews, strict=True)}
            free = 'keep' if values['keep'] > 0 else 'hold'
            choices = ('teach',) if c.same_origin else ('check', 'teach')
            result.append(Offer(c, free, tuple((a, values[a]-max(0., values['keep'])) for a in choices)))
        for o in options:
            result.append(Offer(o.case, 'keep', (('check', -self.suppressed.value(o.features())),)))
        return tuple(result)

    def pack(self):
        return encode(dict(schema='vw-fr-1', rates=[(r.available, r.correct)
                                                   for r in (*self.reviews, self.suppressed)]))

    @classmethod
    def unpack(cls, raw, expected):
        if type(raw) is not bytes or pin(raw) != expected:
            raise ValueError('wrong factor model')
        try:
            rows = tuple(Rates(tuple(a), tuple(b)) for a, b in parse_json(raw)['rates'])
            result = cls(rows[:-1], rows[-1])
        except (KeyError, IndexError, TypeError) as err:
            raise ValueError('invalid factors') from err
        if result.pack() != raw:
            raise ValueError('noncanonical factors')
        return result


def direct(head, initiative, cases, options):
    """Same historical observations, unsplit FA/FE reward per application."""
    result = []
    for c in cases:
        o = notice(head, c)
        result.append(Offer(c, o.free, tuple((a, g/(1+c.uses)) for a, g in o.gains)))
    return tuple(result) + tuple(Offer(o.case, 'keep', (('check', initiative.benefit(o)/(1+o.demand)),))
                                  for o in options)


class Demand:
    """Posterior over period starts on an arbitrary fixed routing alphabet.

    The host supplies 1 histogram after each closed period. The last confirmed
    host digest and the mapping of topics to positions belong to the caller.
    """
    def __init__(self, history, hazard=.1):
        if (type(history) is not tuple or not history or type(hazard) is not float
                or not 0 < hazard < 1):
            raise ValueError('invalid prior')
        self.prior = (1,) * len(history)
        self._check(history)
        self.hazard = hazard
        self.total = _extend(self.prior, history)
        self.states = ((self.total, 0.),)
        self.clock = 0

    def _check(self, row):
        if (type(row) is not tuple or len(row) != len(self.prior)
                or any(type(n) is not int or n < 0 for n in row) or sum(row) >= 2**31):
            raise ValueError('invalid traffic')

    def observe(self, epoch, row):
        if type(epoch) is not int or epoch != self.clock:
            raise ValueError('repeated or missing traffic')
        self._check(row)
        if sum(row):
            proposed = [(counts, p+log(1-self.hazard)) for counts, p in self.states]
            proposed.append((self.prior, log(self.hazard)))
            joint = [(_extend(counts, row), p+_log_evidence(counts, row)) for counts, p in proposed]
            peak = max(p for _, p in joint)
            norm = peak + log(fsum(exp(p-peak) for _, p in joint))
            self.states = tuple((counts, p-norm) for counts, p in joint)
            self.total = _extend(self.total, row)
        self.clock += 1
        return exp(self.states[0][1]) < .5

    def estimate(self, *, count=False):
        if count:
            return tuple(n/sum(self.total) for n in self.total)
        return tuple(fsum(exp(p)*c[i]/sum(c) for c, p in self.states)
                     for i in range(len(self.prior)))


def ordered(offers, topics, shares, budget):
    """Best *exact-spend* bundle, ordered by gain per unit for staged release.

    Exact spending is an experimental control, not a recommendation to buy
    a negative gain. Infeasible remainders must never be silently discarded.
    """
    if (type(offers) is not tuple or any(type(o) is not Offer for o in offers)
            or len({o.case.key for o in offers}) != len(offers)
            or type(budget) is not int or budget < 0 or type(topics) is not tuple
            or len(topics) != len(offers) or type(shares) is not tuple
            or any(type(t) is not int or not 0 <= t < len(shares) for t in topics)
            or any(type(p) not in (float, int) or not 0 <= p <= 1 for p in shares)
            or abs(fsum(shares)-1) > 1e-8):
        raise ValueError('invalid allocation')
    states = {0:(0., ())}
    for i in sorted(range(len(offers)), key=lambda j: offers[j].case.key):
        new = states.copy()
        for a, g in sorted(offers[i].gains):
            gain = g*shares[topics[i]]
            for cost, (value, path) in states.items():
                target = cost+PRICE[a]
                if target > budget:
                    continue
                total = value+gain
                if not isfinite(total):
                    raise ValueError('nonfinite gain')
                if target not in new or total > new[target][0]:
                    new[target] = total, path+((i, a, gain/PRICE[a]),)
        states = new
    if budget not in states:
        raise ValueError('unreachable price')
    best = sorted(states[budget][1], key=lambda z: (-z[2], offers[z[0]].case.key))
    return tuple((i, a) for i, a, _ in best)


def initial(offers, topics, shares, budget, *, reserve=True):
    path = ordered(offers, topics, shares, budget)
    actions = [o.free for o in offers]
    left = budget
    for i, a in path:
        if reserve and left <= budget//2:
            break
        actions[i] = a
        left -= PRICE[a]
    return tuple(actions), left


def finish(offers, topics, shares, actions, left):
    if (type(actions) is not tuple or len(actions) != len(offers)
            or any(type(a) is not str or a != o.free and a not in dict(o.gains)
                   for o, a in zip(offers, actions, strict=True))):
        raise ValueError('foreign first allocation')
    open_slots = [i for i, a in enumerate(actions) if not PRICE[a]]
    result = list(actions)
    for j, a in ordered(tuple(offers[i] for i in open_slots), tuple(topics[i] for i in open_slots),
                        shares, left):
        result[open_slots[j]] = a
    return tuple(result)
