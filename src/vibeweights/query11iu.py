"""One optional paid intervention per receiver, learned from whole-job gains."""
from dataclasses import dataclass

import numpy as np

from .effort11hy import Learner, Snapshot
from .specialists11gh import dot, vector

WIDTH = 24
PRICE = 100_000  # 0.1 completed jobs, forecasts in millionths
ACTIONS = ('ask', 'replay')


@dataclass(frozen=True, slots=True)
class Offer:
    state: Snapshot
    question: tuple
    features: tuple


def propose(state, demand, pool):
    """The host supplies unused patterns only, randomly ordered before selection."""
    if (type(state) is not Snapshot or type(demand) is not int or not 1 <= demand <= 24
            or type(pool) is not tuple or not pool):
        raise ValueError('invalid offer')
    n = len(state.bank)
    seen = {x for x, _ in state.lessons}
    if state.origin:
        seen.update(x for x, _ in state.origin[1])
    for x in pool:
        if any(abs(v) != 1 for v in vector(x, n)) or x in seen:
            raise ValueError('invalid or reused question')
        seen.add(x)
    margins = [dot(state.bank, x) for x in pool]
    i = min(range(len(pool)), key=lambda j: abs(margins[j]))
    strength = sum(map(abs, state.bank)) or 1
    features = (*state.signals, 100*demand//24, 100*abs(margins[i])//strength,
                100*sum(map(abs, margins))//(len(pool)*strength),
                100*int((dot(state.projected, pool[i]) < 0) != (margins[i] < 0)))
    return Offer(state, pool[i], features)


def fit(samples):
    """Ridge on signed differences of complete three-part successes vs IF."""
    x, y = [], []
    for features, totals in samples:
        x.append(vector(features, WIDTH))
        base, ask, replay = vector(totals, 3)
        if min(totals) < 0 or max(totals) > 24:
            raise ValueError('invalid outcome count')
        y.append((ask-base, replay-base))
    if not x:
        raise ValueError('no teaching')
    a = np.asarray(x, dtype=np.float64)/100
    c = np.linalg.solve(a.T@a + 4*np.eye(WIDTH), a.T@np.asarray(y))
    return tuple(tuple(round(float(v)*10000) for v in row) for row in c.T)


def choose(offers, coefficients, policy='learned'):
    """Positive utility only. Error controls use the bank's own paid mistakes."""
    if (type(offers) is not tuple or not offers or any(type(o) is not Offer for o in offers)
            or len({o.state.word for o in offers}) != len(offers)
            or type(coefficients) is not tuple or len(coefficients) != 2):
        raise ValueError('invalid allocation')
    ordered = sorted(offers, key=lambda o: o.state.word)
    if policy in ('error_ask', 'error_replay'):
        return policy[6:], max(ordered, key=lambda o: o.state.signals[9])
    if policy not in ('learned', 'no_ask', 'no_replay', 'free'):
        raise ValueError('invalid policy')
    best = 0 if policy == 'free' else PRICE
    result = ('wait', None)
    for o in ordered:
        for action, row in zip(ACTIONS, coefficients, strict=True):
            score = dot(vector(row, WIDTH), vector(o.features, WIDTH))
            if policy != 'no_'+action and score > best:
                best = score
                result = action, o
    return result


class Question:
    """Single-use continuation from a paid IF snapshot. No target on timeout."""
    def __init__(self, state, x):
        if type(state) is not Snapshot or not state.origin or state.origin[0] != state.word:
            raise ValueError('unbound history')
        propose(state, 1, (x,))
        self._agent = Learner.from_paid(*state.origin)
        for pattern, sign in state.lessons:
            prior = self._agent.issue(pattern)
            self._agent.finish(prior, prior.answer == int(sign < 0))
        rebuilt = self._agent.snapshot()
        # Missing contacts never update weights. They remain in the original log.
        if (rebuilt.projected, rebuilt.bank) != (state.projected, state.bank):
            raise ValueError('incompatible IF history')
        self.ticket = self._agent.issue(x)

    def settle(self, ticket, success):
        self._agent.finish(ticket, success)
        return self._agent.snapshot().bank
