"""Small reversible edits on a BZ predictor with orthonormal object keys."""
from dataclasses import dataclass

import numpy as np

ARMS = ('base', 'table', 'row', 'direction', 'random', 'full')


def check_log(log, size):
    """Three unsigned bytes per event: sequence, object, value."""
    prev = 0
    for seq, obj, value in log:
        if (any(type(i) is not int for i in (seq, obj, value))
                or not prev < seq <= 255 or not 0 <= obj < size or not 0 <= value < 4):
            raise ValueError('invalid revision')
        prev = seq


def revoke(log, seq, size):
    check_log(log, size)
    if type(seq) is not int or seq not in {rev for rev, _, _ in log}:
        raise ValueError('missing revision')
    key = next(obj for rev, obj, _ in log if rev == seq)
    if any(rev > seq and obj == key for rev, obj, _ in log):
        raise ValueError('dependent revision')
    return tuple(entry for entry in log if entry[0] != seq)


@dataclass(frozen=True)
class EditSpace:
    keys: np.ndarray
    references: np.ndarray
    zero_move: np.ndarray
    direction: np.ndarray
    random: np.ndarray


def space(keys, anchors, calibration, zero_move, base, seed):
    if not np.allclose(keys @ keys.T, np.eye(len(keys)), atol=1e-12, rtol=0):
        raise ValueError('nonorthogonal object codes')
    observed = keys[calibration] @ base[0]
    _, s, axes = np.linalg.svd(observed - observed.mean(0), full_matrices=False)
    if s[2] <= s[0]*1e-10:
        raise ValueError('insufficient rank')
    random = np.linalg.qr(np.random.default_rng(seed).normal(size=(len(base[1]), 3)))[0]
    return EditSpace(keys, anchors[:, 0], zero_move, axes[:3].T, random)


def _step(weights, x, value):
    a, b, w, d = weights
    h = np.tanh(x @ a + b)
    z = h @ w + d
    grad = np.exp(z-z.max())
    grad /= grad.sum()
    grad[value] -= 1
    back = (w @ grad) * (1-h*h)
    return (a - .1*np.outer(x, back), b - .1*back, w - .1*np.outer(h, grad), d - .1*grad)


def apply(weights, table, arm, ctx, event):
    """One intervention, without access to the evaluation set."""
    check_log((event,), len(ctx.keys))
    _, obj, value = event
    a, b, w, d = weights
    key = ctx.keys[obj]
    ref = int(ctx.references[value])
    if arm == 'base':
        return weights, table
    if arm == 'table':
        return weights, {**table, obj: ref}
    if arm == 'full':
        return _step(weights, key + ctx.zero_move, value), table
    delta = (ctx.keys[ref]-key) @ a
    if arm in ('direction', 'random'):
        axes = ctx.direction if arm == 'direction' else ctx.random
        delta = (delta @ axes) @ axes.T
    elif arm != 'row':
        raise ValueError('unknown arm')
    return (a + np.outer(key, delta), b, w, d), table


def replay(base, ctx, arm, log):
    check_log(log, len(ctx.keys))
    state = base, {}
    for entry in log:
        state = apply(*state, arm, ctx, entry)
    return state


def answers(weights, table, keys, x, objects, explicit):
    """Only the external table uses the structured envelope at query time."""
    if table:
        x = x.copy()
        for obj, ref in table.items():
            x[(objects == obj) & ~explicit] += keys[ref] - keys[obj]
    a, b, w, d = weights
    z = np.tanh(x @ a + b) @ w + d
    if not np.isfinite(z).all():
        raise ValueError('nonfinite output')
    return z.argmax(1)
