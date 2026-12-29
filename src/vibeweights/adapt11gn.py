"""Fit a small correction to GG2 from completed local workshops."""
from dataclasses import dataclass

import numpy as np

from . import partial11gg2 as gg

ARMS = ('vote', 'threshold', 'smooth', 'fixed', 'cumulative', 'recent')


def balance(history, word):
    a, b = gg.hist(history, word)
    return tuple(x-y for x, y in zip(a, b, strict=True))


def update(history, targets, head):
    """One new block of independently paid labels, no exam actions or truths."""
    if (type(history) is not tuple or type(targets) is not tuple or
            any(type(row) is not tuple or len(row) != 3 for row in history+targets)):
        raise ValueError('mutable or malformed workshop')
    for w in gg.WORDS:
        if sum(r[0] == w for r in history) != 6 or sum(r[0] == w for r in targets) != 2:
            raise ValueError('incomplete workshop')
    gg.hist(targets, gg.WORDS[0])
    rows = []
    for w, a, r in targets:
        value = (1 if a == gg.ACTIONS[0] else -1)*(2*r-2)*gg.UNIT
        rows.append((balance(history, w), value-gg.score(head, history, w)))
    return tuple(rows)


@dataclass(frozen=True)
class Fit:
    normal: tuple = ((0,)*7,)*6

    def __post_init__(self):
        if (type(self.normal) is not tuple or len(self.normal) != 6
                or any(type(r) is not tuple or len(r) != 7 or any(type(x) is not int for x in r)
                       for r in self.normal)
                or any(self.normal[i][i] < 0 or self.normal[i][j] != self.normal[j][i]
                       for i in range(6) for j in range(6))):
            raise ValueError('malformed sufficient statistics')

    def plus(self, block):
        if (type(block) is not tuple or len(block) != 8
                or any(type(r) is not tuple or len(r) != 2 for r in block)
                or any(type(x) is not tuple or len(x) != 6 or any(type(v) is not int for v in x)
                       or sum(map(abs, x)) not in (0, 2, 4, 6)
                       or type(y) is not int or abs(y) > 13*gg.UNIT for x, y in block)):
            raise ValueError('invalid workshop contribution')
        values = [list(r) for r in self.normal]
        for x, y in block:
            for i, size in enumerate(x):
                for j, v in enumerate((*x, y)):
                    values[i][j] += size*v
        return Fit(tuple(map(tuple, values)))

    def coefficients(self):
        matrix = np.asarray(self.normal, dtype=np.float64)
        beta = np.linalg.solve(matrix[:, :6]+24*np.eye(6), matrix[:, -1])
        return tuple(round(float(c)) for c in beta)


def predict(head, history, cumulative, recent):
    weights = {arm: {} for arm in ARMS}
    for word in gg.WORDS:
        local = gg.scores(head, history, word)
        for arm in ('vote', 'threshold', 'smooth'):
            weights[arm][word] = local[arm]
        weights['fixed'][word] = local['learned']
        for arm, beta in (('cumulative', cumulative), ('recent', recent)):
            correction = sum(x*y for x, y in zip(balance(history, word), beta, strict=True))
            weights[arm][word] = local['learned']+correction
    return [weights[arm] for arm in ARMS]
