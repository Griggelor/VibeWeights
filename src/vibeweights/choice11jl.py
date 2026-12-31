"""Forecast a paid channel or a GS displacement before observing outcomes."""
from dataclasses import dataclass
from fractions import Fraction

from . import budget11jf as jf
from . import displace11ia as ia

CHECKED = ('filter', 'all', 'window', 'confirm', 'two', 'jf')


@dataclass(frozen=True, slots=True, eq=False)
class Plan:
    index: int
    probability: Fraction
    repeat: bool


@dataclass(frozen=True, slots=True, eq=False)
class Decision:
    plan: Plan
    first: bool | None
    agree: bool
    # One entry per distinct question. None leaves IF unchanged.
    lessons: tuple


class Channel:
    """One clock tick per task, also when a paid answer never arrives."""

    def __init__(self, mode):
        if mode not in CHECKED:
            raise ValueError('unknown channel')
        self.mode = mode
        self._good = Fraction(1, 2)
        self._history = []
        self._pending = None

    def plan(self, index):
        if self._pending is not None or type(index) is not int or index != len(self._history):
            raise ValueError('outstanding or unordered question')
        if self.mode in ('window', 'all', 'jf'):
            past = self._history if self.mode == 'all' else self._history[-8:]
            obs = [ok for ok, same in past if ok is not None and (same or self.mode != 'jf')]
            p = Fraction(1+sum(obs), 2+len(obs))
        else:
            p = Fraction(1, 2)+self._good*Fraction(3, 10)
        repeat = self.mode in ('confirm', 'jf') or self.mode != 'two' and 4*p <= 3
        self._pending = Plan(index, p, repeat)
        return self._pending

    def decide(self, ticket, first, second, *, copy):
        if (type(ticket) is not Plan or ticket is not self._pending or type(copy) is not bool
                or any(v is not None and type(v) is not bool for v in (first, second))
                or copy and (not ticket.repeat or first is None or first != second)):
            raise ValueError('inconsistent answers or stale plan')
        accept = 5*ticket.probability > 3
        agree = ticket.repeat and first is not None and first == second
        if not ticket.repeat:
            updates = (first, second) if accept else (None, None)
        elif self.mode == 'jf':
            updates = (first if agree and accept else None,)
        elif agree and not copy:
            updates = (first,)
        elif first is None or second is None or copy:
            updates = ((first if first is not None else second) if accept else None,)
        else:
            updates = (None,)
        self._pending = Decision(ticket, first, agree, updates)
        return self._pending

    def resolve(self, decision, truth):
        if type(decision) is not Decision or decision is not self._pending or type(truth) is not bool:
            raise ValueError('foreign or repeated resolution')
        hit = None if decision.first is None else decision.first == truth
        p = self._good
        if hit is not None:
            likelihood = Fraction(4 if hit else 1, 5)
            p = p*likelihood / (p*likelihood+(1-p)/2)
        self._good = (1+14*p)/16
        self._history.append((hit, decision.agree))
        self._pending = None


def _check_features(x):
    if (type(x) is not tuple or len(x) != 12 or any(type(v) is not int for v in x)
            or x[0] != 100 or x[1] not in (-50, -25)):
        raise ValueError('invalid public IA vector')


@dataclass(frozen=True, slots=True)
class Curve:
    mean: int
    slopes: tuple

    def predict(self, x):
        return Fraction(self.mean+ia.predict(x, self.slopes), ia.UNIT)


def learn(samples, groups):
    """Fit the four centered regressions using one paid choice per pair."""
    if type(samples) is not tuple or any(type(s) is not tuple or len(s) != 2 for s in samples):
        raise ValueError('incomplete FT observations')
    reference = jf.prices(tuple(r for x, r in samples), groups)
    for x, r in samples:
        _check_features(x)
        if x[1] != 25*(r.cap-4):
            raise ValueError('inconsistent cap')
    models = []
    for hold in (False, True):
        group = [(x, r) for x, r in samples if r.changed and r.held == hold]
        if not group:
            return (), reference
        for key in ('early', 'late'):
            rows = [(x, getattr(r, key)*ia.UNIT) for x, r in group]
            mean = round(Fraction(sum(y for _, y in rows), len(rows)))
            slopes = ia.fit(tuple((x, y-mean) for x, y in rows))
            models.append(Curve(mean, slopes))
    return tuple(models), reference


def estimate(x, models):
    _check_features(x)
    if type(models) is not tuple or len(models) not in (0, 4) or any(type(m) is not Curve for m in models):
        raise ValueError('invalid FT models')
    if not models:
        return Fraction(), Fraction()
    a, b, c, d = (m.predict(x) for m in models)
    return c-a, d-b


def purchase(policy, x, changed, fit, coin):
    _check_features(x)
    if type(changed) is not bool or type(coin) is not bool:
        raise ValueError('invalid reservation')
    if policy in ('random', 'hold', 'flex'):
        return changed and (coin if policy == 'random' else policy == 'hold')
    models, ref = fit
    cap = 4+x[1]//25
    early, late = estimate(x, models)
    values = dict(learned=early+late, late=late, price=sum(ref[cap]), pool=sum(ref[0]))
    if policy not in values:
        raise ValueError('unknown reservation policy')
    return changed and values[policy] > 0
