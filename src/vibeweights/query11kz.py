"""PT11KZ. Buy a second prediction only for its potential future value."""
from dataclasses import dataclass
from math import isfinite

import numpy as np

from .strategy11kr import METHODS

ROUNDS, BATCH = 12, 16
HALF = METHODS.index('half')
POLICIES = ('learned', 'random', 'doubling', 'full', 'frozen')


@dataclass(frozen=True, slots=True)
class Forecast:
    """Empirical distribution of (net repairs, probability) for one lesson."""
    masses: tuple

    def __post_init__(self):
        if (not self.masses or any(type(v) is not int or not -64 <= v <= 16
                or not isfinite(p) or p <= 0 for v, p in self.masses)
                or abs(sum(p for _, p in self.masses) - 1) > 1e-10):
            raise ValueError('invalid KZ forecast')

    def decision(self, total, observations, remaining):
        # Four lessons of prior weight. Estimate the benefit of a sign
        # reversal after one more sample, before its outcome is known.
        score = 4 * sum(v * p for v, p in self.masses) + total
        use = round(score, 9) > 0
        reversal = sum(p * max(0, (score + v) * (-1 if use else 1))
                       for v, p in self.masses)
        value = remaining * reversal / (5 + observations)
        return use, round(value, 9) > BATCH / 64


class History:
    """Age-matched KK contexts. No school or donor identity enters distances."""

    def __init__(self, rows):
        self.buckets = {}
        for step in range(ROUNDS):
            same = [r for r in rows if r['t'] == step and r['x'][6] > 0]
            if not same or any(r['x'][0] != 2 + 2 * step for r in same):
                raise ValueError('incomplete KZ history')
            x = np.asarray([r['x'][1:] for r in same], float)
            scale = x.std(axis=0)
            scale[scale == 0] = np.inf
            effects = [r['effects'][HALF] for r in same]
            self.buckets[step] = x, scale, effects

    def forecast(self, step, context, price):
        if (type(price) is not int or price not in (1, 4)
                or len(context) != 7 or context[0] != 2 + 2 * step):
            raise ValueError('unexpected KZ context')
        x, scale, effects = self.buckets[step]
        distance = (((x - context[1:]) / scale) ** 2).sum(axis=1)
        weights = 1 / (1 + distance)
        mass = {}
        for (r, h), weight in zip(effects, weights / weights.sum(), strict=True):
            delta = r - price * h
            mass[delta] = mass.get(delta, 0.) + float(weight)
        return Forecast(tuple(sorted(mass.items())))


class Lease:
    """A retained offer cannot extend its deadline or undo recall."""

    def __init__(self):
        self._active = None
        self._seen = set()
        self._step = 0

    def admit(self, step, key, *, until=ROUNDS, recall=False):
        if (type(step) is not int or step != self._step or type(key) is not str
                or not key or type(recall) is not bool or type(until) is not int
                or not 1 <= until <= ROUNDS):
            raise ValueError('invalid lease')
        if key == self._active and until != self._until:
            raise ValueError('lease deadline changed')
        if key != self._active:
            self._active = key if key not in self._seen else None
            self._seen.add(key)
            self._until = until
        if recall or step >= until:
            self._active = None
        self._step += 1
        return self._active


@dataclass(frozen=True, slots=True)
class Decision:
    use: bool
    check: bool


class Gate:
    """One experiment arm. Only paid, delayed, paired outcomes train it."""

    def __init__(self, policy, delay, price):
        if (policy not in POLICIES or type(delay) is not int or delay not in (0, 2)
                or type(price) is not int or price not in (1, 4)):
            raise ValueError('invalid KZ gate')
        self.policy, self.delay, self.price = policy, delay, price
        self._next, self._active = 0, None
        self._pending = {}
        self._retired = set()
        self._reset()

    def _reset(self):
        self._score = self._count = 0
        self._due, self._gap = 0, 1

    def decide(self, step, revision, forecast, *, until=ROUNDS, sample=False):
        if (type(step) is not int or step != self._next or step >= ROUNDS
                or type(until) is not int or not 1 <= until <= ROUNDS
                or type(sample) is not bool or sample and self.policy != 'random'
                or revision is not None and (type(revision) is not str or not revision
                    or revision in self._retired or step >= until)
                or forecast is not None and (revision is None or type(forecast) is not Forecast)
                or sample and forecast is None
                or any(t + self.delay < step for t in self._pending)):
            raise ValueError('invalid KZ transition')
        if revision != self._active:
            if self._active is not None:
                self._retired.add(self._active)
            self._active = revision
            self._reset()
        self._next += 1
        if forecast is None:
            return Decision(False, False)
        remaining = max(0, until - step - 1 - self.delay)
        use, worth = forecast.decision(self._score, self._count, remaining)
        check = {'learned': worth, 'doubling': step >= self._due, 'random': sample,
                 'full': True, 'frozen': False}[self.policy]
        if check:
            self._pending[step] = revision
            self._due = ROUNDS
        return Decision(use, check)

    def feedback(self, step, repairs, harms):
        """Called after the choice at step + delay. Expired pairs count only in audit."""
        if (any(type(i) is not int or i < 0 for i in (step, repairs, harms))
                or repairs + harms > BATCH or step not in self._pending
                or step + self.delay != self._next - 1):
            raise ValueError('unpaid, mistimed or duplicate KZ feedback')
        if self._pending.pop(step) != self._active:
            return False
        delta = repairs - self.price * harms
        self._score += delta
        self._count += 1
        self._gap = 1 if delta > 0 else 2 * self._gap
        self._due = step + self._gap
        return True

    def close(self):
        if self._next != ROUNDS or any(t + self.delay < ROUNDS for t in self._pending):
            raise ValueError('unfinished KZ stream')
        late = len(self._pending)
        self._pending.clear()
        self._active = None
        self._reset()
        self._next += 1
        return late
