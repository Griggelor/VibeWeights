"""One checked contact or one paid path. Never train on the evaluator's score."""
from dataclasses import dataclass
from fractions import Fraction

from . import grants11gy as gy
from .visibility11gu import Report

CHECKED = ('recent', 'all', 'consensus', 'naive')


@dataclass(frozen=True, slots=True, eq=False)
class Verdict:
    # Capability bound to the receiver. A copied receipt cannot complete a job.
    index: int
    first: bool
    agree: bool
    probability: Fraction
    accept: bool


class Channel:
    """One running channel per policy. Delayed resolution after the decision."""
    def __init__(self, policy):
        if policy not in CHECKED:
            raise ValueError('unknown channel policy')
        self.policy = policy
        self._closed = []
        self._pending = None

    def commit(self, index, first, second, *, copy):
        if (self._pending is not None or type(index) is not int or index != len(self._closed)
                or any(type(v) is not bool for v in (first, second, copy))
                or (copy and first != second)):
            raise ValueError('invalid report order or provenance')
        agree = copy or first == second
        sample = self._closed if self.policy == 'all' else self._closed[-8:]
        good = [hit for same, hit in sample if same or self.policy == 'naive']
        p = Fraction(1+sum(good), 2+len(good))
        if self.policy == 'naive':
            p = p*p / (p*p+(1-p)**2)
        accepted = agree and (self.policy == 'consensus' or 5*p > 3)
        self._pending = Verdict(index, first, agree, p, accepted)
        return self._pending

    def resolve(self, ticket, correct):
        if type(ticket) is not Verdict or self._pending is not ticket or type(correct) is not bool:
            raise ValueError('foreign or repeated settlement')
        self._closed.append((ticket.agree, ticket.first == correct))
        self._pending = None


@dataclass(frozen=True, slots=True)
class Outcome:
    group: int
    pair: int
    cap: int
    changed: bool
    held: bool
    early: int
    late: int

    def __post_init__(self):
        if (any(type(n) is not int for n in (self.group, self.pair, self.cap, self.early, self.late))
                or self.group < 0 or self.pair not in range(3) or self.cap not in (2, 3)
                or type(self.changed) is not bool or type(self.held) is not bool
                or min(self.early, self.late) < 0 or max(self.early, self.late) > 160):
            raise ValueError('invalid FT observation')


def observed(reports):
    if type(reports) is not tuple or len(reports) != 4 or any(type(r) is not Report for r in reports):
        raise ValueError('need four visible FT reports')
    return sum(sum(r.counts) for r in reports)


def prices(rows, groups):
    """Difference in means, including real zero outcomes, excluding no-ops."""
    if (type(rows) is not tuple or type(groups) is not tuple or not groups
            or any(type(g) is not int for g in groups) or len(set(groups)) != len(groups)
            or any(type(r) is not Outcome for r in rows)
            or [(r.group, r.pair) for r in rows] != [(g, i) for g in groups for i in range(3)]):
        raise ValueError('unordered or incomplete randomized sample')
    model = {}
    for cap in (0, 2, 3):
        data = [r for r in rows if r.changed and cap in (0, r.cap)]
        arms = [[r for r in data if r.held == v] for v in (False, True)]

        def change(key):
            if not all(arms):
                return Fraction()
            a, b = [Fraction(sum(getattr(r, key) for r in arm), len(arm)) for arm in arms]
            return b-a

        model[cap] = change('early'), change('late')
    return model


def allocate(rates, opening, hold):
    if (type(hold) is not bool or type(opening) is not int or opening not in (2, 3)
            or type(rates) is not tuple or len(rates) != 4):
        raise ValueError('invalid opening')
    flex = gy.order(rates, opening)
    alt = gy.order(rates, opening-1)
    return (alt if hold else flex), flex != alt
