"""One decision on a single FT activity from a private local state and offered weights."""
from dataclasses import dataclass

import numpy as np

from .meaning11ft import ACTIONS
from .specialists11gh import UNIT, rounded

COST = {'skip': 0, 'one': 1, 'teach': 2, 'import': 1, 'check': 2}
WIDTH = {'gate': 18, 'one': 12, 'teach': 12, 'import': 12, 'check': 12}


def vector(v):
    return type(v) is tuple and len(v) == 4 and all(type(x) is int for x in v)


@dataclass(frozen=True, slots=True)
class State:
    local: tuple
    counts: tuple
    offers: tuple
    demand: tuple

    def __post_init__(self):
        if (not vector(self.local) or not vector(self.counts) or min(self.counts) < 0
                or any(x and not n for x, n in zip(self.local, self.counts, strict=True))
                or not vector(self.demand) or min(self.demand) < 1
                or type(self.offers) is not tuple or any(not vector(v) for v in self.offers)
                or any(abs(x) > 5*UNIT for v in (self.local, *self.offers) for x in v)):
            raise ValueError('invalid GG2 decision state')

    def proposal(self, i):
        if type(i) is not int or not 0 <= i < 4:
            raise ValueError('unknown activity')
        if not self.offers:
            return 0
        return rounded(sum(v[i] for v in self.offers), len(self.offers))

    def action(self, i):
        offered = self.proposal(i)
        return ACTIONS[int(offered < 0 if offered else self.local[i] >= 0)]


@dataclass(frozen=True, slots=True)
class Plan:
    kind: str
    index: int
    action: str | None
    cost: int
    value: int

    def __post_init__(self):
        if (type(self.kind) is not str or self.kind not in COST or type(self.index) is not int
                or type(self.cost) is not int or self.cost != COST[self.kind] or type(self.value) is not int
                or (self.index != -1 or self.value != 0 if self.kind == 'skip' else not 0 <= self.index < 4)
                or (self.action is not None if self.kind in ('skip', 'import')
                    else type(self.action) is not str or self.action not in ACTIONS)):
            raise ValueError('invalid inquiry')


def features(s, i):
    own, donor = s.local[i], s.proposal(i)
    votes = sum((x[i] > 0)-(x[i] < 0) for x in s.offers)
    related = sum((p > 0)-(p < 0) for p in (v*s.proposal(j) for j, v in enumerate(s.local) if j != i))
    strength, signal = rounded(abs(own), 10000), rounded(abs(donor), 10000)
    disagreement = bool(donor) and (own < 0) != (donor < 0)
    return (100, 100*int(not s.counts[i]), 100*int(not own), strength, signal, 30*abs(votes),
            30*related, 100*int(not s.offers), 100*int(disagreement), strength*disagreement,
            signal*disagreement, signal*int(not s.counts[i]))


def controls(s, i, visible):
    if type(visible) is not int or not 0 <= visible <= 5:
        raise ValueError('invalid paid observation')
    return features(s, i)+tuple(100*int(visible == r) for r in range(6))


def fit(rows, width):
    """Signed score difference targets from randomized paid actions."""
    if (type(width) is not int or width < 1 or type(rows) not in (tuple, list) or not rows
            or any(type(row) is not tuple or len(row) != 2 or type(row[0]) is not tuple
                   or len(row[0]) != width or any(type(v) is not int for v in row[0])
                   or type(row[1]) is not int for row in rows)):
        raise ValueError('invalid calibration')
    x = np.asarray([a for a, _ in rows], dtype=np.float64)/100
    y = np.asarray([b for _, b in rows])
    beta = np.linalg.solve(x.T@x + np.eye(width)*16, x.T@y)
    return [round(UNIT*float(v)) for v in beta]


def effect(model, kind, x):
    if type(model) is not dict or type(model.get(kind)) is not list:
        raise ValueError('missing inquiry model')
    coefficients = model[kind]
    if len(coefficients) != WIDTH[kind] or any(type(c) is not int for c in coefficients):
        raise ValueError('invalid inquiry coefficients')
    return rounded(sum(a*b for a, b in zip(coefficients, x, strict=True)), 100)


def admit(state, gate, i, visible, updated):
    return (state.proposal(i) != 0 and (state.proposal(i) < 0) != (updated < 0)
            and effect(gate, 'gate', controls(state, i, visible)) > 0)


def quotes(state, model):
    if type(state) is not State:
        raise ValueError('expected closed workshop')
    bids = [Plan('skip', -1, None, 0, 0)]
    for i, size in enumerate(state.demand):
        x = features(state, i)
        for kind in ('one', 'teach', 'import', 'check'):
            if kind in ('import', 'check') and not state.proposal(i):
                continue
            if kind == 'import' and not x[8]:
                continue
            value = size*effect(model, kind, x)
            action = None if kind == 'import' else state.action(i)
            bids.append(Plan(kind, i, action, COST[kind], value))
    return tuple(bids)


def best(state, model, limit=2, *, exclude=()):
    if type(limit) is not int or not 0 <= limit <= 2 or 'skip' in exclude:
        raise ValueError('invalid inquiry budget')
    return max((p for p in quotes(state, model) if p.cost <= limit and p.kind not in exclude),
               key=lambda p: (p.value, -p.cost))


def execute(state, model, plan, visible, updated_local):
    """The host binds the authorized lesson to the updated local scores."""
    if (type(plan) is not Plan or plan not in quotes(state, model) or not vector(updated_local)
            or any(abs(x) > 5*UNIT or (j != plan.index and x != state.local[j])
                   for j, x in enumerate(updated_local))):
        raise ValueError('unconfirmed inquiry or changed other activity')
    i = plan.index
    if plan.action is None:
        if visible is not None or updated_local != state.local:
            raise ValueError('unpaid lesson')
    elif type(visible) is not int or not 0 <= visible <= 5:
        raise ValueError('missing or invalid lesson')
    values = list(updated_local)
    if plan.kind == 'import' or (plan.kind == 'check' and admit(state, model, i, visible, values[i])):
        values[i] = state.proposal(i)
        return tuple(values), i
    return tuple(values), None


@dataclass(frozen=True, slots=True)
class Layer:
    """A single revocable proposal, never merged into subsequent observations."""
    local: tuple
    slot: int | None
    proposal: int | None

    def __post_init__(self):
        if (not vector(self.local) or any(abs(v) > 5*UNIT for v in self.local)
                or (self.proposal is not None if self.slot is None else
                    type(self.slot) is not int or not 0 <= self.slot < 4
                    or type(self.proposal) is not int or not 0 < abs(self.proposal) <= 5*UNIT)):
            raise ValueError('invalid overlay')

    def learn(self, updated):
        return Layer(updated, self.slot, self.proposal)

    def apply(self):
        return tuple(self.proposal if i == self.slot else v for i, v in enumerate(self.local))

    def withdraw(self, index):
        if type(index) is not int or index != self.slot:
            raise ValueError('inactive contribution')
        return Layer(self.local, None, None)
