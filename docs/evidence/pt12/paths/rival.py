"""Independent committee baseline for the PT12 active-question interface.

Each anonymous stream forms a separate hypothesis ranking.  Rankings are mixed,
not multiplied: a weak source cannot cancel a strong one.  The shared question
is chosen by posterior disagreement, and the same answers constrain all paths.
"""
import math
import numpy as np
from vibeweights import choice12, growth12, head12


def _pick(balance):
    # Complementary inputs tie analytically. A BLAS reduction must not decide
    # the next question (and thus the remainder of the entire lesson).
    return int(np.argmin(np.round(balance,10)))


def learn(teach, extra, streams, oracle, budget=8):
    keys = tuple(teach) + tuple(extra)
    growth12._points(keys)
    if len(streams) != 4 or any(len(s) != len(teach) for s in streams):
        raise ValueError('expected four complete streams')
    if type(budget) is not int or budget < 0:
        raise ValueError('invalid budget')
    data = np.asarray(streams, dtype=float)
    if not np.isfinite(data).all() or np.max(np.abs(data), initial=0) > 1e50:
        raise ValueError('invalid stream')
    weights, votes, prior = choice12._space(keys)
    # Add constant classifiers: a unanimous committee can otherwise be forced
    # into a nonconstant decision by the fixed sparse hypothesis space.
    weights = list(weights) + [(0,) * 21 + (-1,), (0,) * 21 + (1,)]
    votes = np.vstack((votes, -np.ones(len(keys)), np.ones(len(keys))))
    prior = np.r_[prior, -2., -2.]
    centered = votes[:, :len(teach)] - votes[:, :len(teach)].mean(axis=1, keepdims=True)
    norms = np.linalg.norm(centered, axis=1)
    data = data - data.mean(axis=1, keepdims=True)
    dn = np.linalg.norm(data, axis=1)
    corr = (centered @ data.T) / np.maximum(1e-12, norms[:, None] * dn[None, :])
    # Source directions are unknown.  Correlation squared is invariant under
    # a sign reversal; independent answers select the correct direction.
    source_scores = 6.0 * corr ** 2
    labels = []
    remaining = list(range(len(keys)))
    for _ in range(min(budget, len(keys))):
        errors = np.zeros(len(weights))
        for j, y in labels:
            errors += votes[:, j] != 2 * y - 1
        # All available evidence participates, even if the space cannot fit
        # every label; a large penalty prefers any consistent candidate.
        base = prior - 12.0 * errors
        path = base[:, None] + source_scores
        maximum = np.max(path)
        mass = np.exp2(path - maximum).sum(axis=1) + np.exp2(base - maximum)
        balance = np.abs(mass @ votes[:, remaining]) / mass.sum()
        j = remaining[_pick(balance)]
        if balance.min() >= 1 - 1e-12:
            break
        y = oracle(keys[j])
        if type(y) is not int or y not in (0, 1):
            raise ValueError('oracle must return a binary int')
        labels.append((j, y))
        remaining.remove(j)
    errors = np.zeros(len(weights))
    for j, y in labels:
        errors += votes[:, j] != 2 * y - 1
    base = prior - 12.0 * errors
    paths = base[:, None] + source_scores
    maximum = max(float(np.max(paths)), float(np.max(base)))
    mass = np.exp2(paths - maximum).sum(axis=1) + np.exp2(base - maximum)
    return choice12._head(weights[int(np.argmax(np.round(mass,10)))])
