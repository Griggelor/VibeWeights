"""Exact fixed-budget review for four lexical heads and reverse CV requests."""
from itertools import combinations
from math import isfinite
from statistics import median

import numpy as np


_SCALE = 10**12
_PAIRS = tuple(combinations(range(8), 2))
_CHECKED = np.array([[i in pair for pair in _PAIRS] for i in range(8)], dtype=np.intp)


def _events(score, median_abs, required):
    """Probability of truth, and of reporting / reporting truthfully before and after review."""
    distance = abs(score)
    if distance <= 1e-10:
        return .5, (0., .5), (0., .5)
    error = .5 / (1 + distance / median_abs)
    reports = float(score * required > 0)
    q = 1 - error if reports else error
    return q, (reports, q), (reports * q, q)


def _cost(a, b):
    """Rows index whether the first word was reviewed, columns the second."""
    qa, pa, ja = a
    qb, pb, jb = b
    return np.array([[round(_SCALE * (4*pa[i]*pb[j] + qa*qb - 5*ja[i]*jb[j]))
                      for j in (0, 1)] for i in (0, 1)], dtype=np.int64)


def select(scores, requests):
    """Return eight topic-word keys. A request contains two keys and the fact sign.

    A third topic determines the direction of the conclusion only. Its identity
    is immaterial for loss, but each request contributes its full multiplicity.
    """
    if len(scores) != 32:
        raise ValueError('expected 32 scores')
    groups = {}
    for key, value in scores.items():
        if (type(key) is not tuple or len(key) != 2 or not all(type(s) is str and s for s in key)
                or isinstance(value, bool) or not isfinite(value)):
            raise ValueError('invalid lexical score')
        groups.setdefault(key[0], []).append(key)
    if len(groups) != 4 or any(len(group) != 8 for group in groups.values()):
        raise ValueError('expected eight words per topic')
    groups = [sorted(group) for _, group in sorted(groups.items())]
    locations, events = {}, {}
    for t, group in enumerate(groups):
        scale = max(1e-10, median(abs(float(scores[key])) for key in group))
        for i, key in enumerate(group):
            locations[key] = t, i
            for sign in (-1, 1):
                events[key, sign] = _events(float(scores[key]), scale, sign)

    # Accumulate costs by word pair before expanding to all topic choices.
    costs = {}
    count = 0
    for first, second, sign in requests:
        count += 1
        if (count > 3072 or first not in locations or second not in locations
                or first[0] == second[0] or type(sign) is not int or abs(sign) != 1):
            raise ValueError('invalid reverse request or budget')
        pair = locations[first], locations[second]
        loss = _cost(events[first, -sign], events[second, 1])
        if pair in costs:
            costs[pair] += loss
        else:
            costs[pair] = loss
    if not count:
        raise ValueError('empty request list')
    interactions = {pair: np.zeros((28, 28), dtype=np.int64) for pair in combinations(range(4), 2)}
    for ((a, i), (b, j)), cost in costs.items():
        matrix = cost[_CHECKED[i, :, None], _CHECKED[j, None, :]]
        if a < b:
            interactions[a, b] += matrix
        else:
            interactions[b, a] += matrix.T
    total = np.zeros((28,)*4, dtype=np.int64)
    for (a, b), matrix in interactions.items():
        total += matrix.reshape(tuple(28 if k in (a, b) else 1 for k in range(4)))
    winner = np.unravel_index(total.argmin(), total.shape)
    return tuple(group[i] for group, index in zip(groups, winner) for i in _PAIRS[index])
