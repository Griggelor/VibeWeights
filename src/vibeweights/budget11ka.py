"""PT11KA. Choose one lesson, one offered direction or neither.

Only the simulator can deliver a label or open the current offer.
All decisions use integer comparisons in sixteenths of a hit.
"""
from dataclasses import dataclass

import numpy as np

ARMS = ('none', 'lesson', 'row', 'nearest', 'double', 'value')
N = 7


def direction(rows):
    # The largest input is 10 * 1024. The integer norm square is exact.
    norm = np.linalg.norm(rows, axis=-1, keepdims=True)
    if np.any(norm == 0):
        raise ValueError('empty KA direction')
    return np.rint(rows * (1024 / norm)).astype(np.int64)


def choose_lesson(head, pool):
    """JP margin using the initial head only. First minimum in shuffled order."""
    scores = pool.astype(float) @ head.T
    best = np.sort(scores, axis=1)[:, -2:]
    return int(np.argmin(best[:, 1] - best[:, 0]))


def head(sums, received):
    own = direction(sums)
    changed = received.any(axis=1)
    if changed.any():
        own[changed] = direction(own[changed] + received[changed])
    return own


@dataclass(frozen=True, slots=True)
class Decision:
    action: str
    checked: bool = False
    pairs: int = 0
    probes: int = 0
    lesson_delta: int = 0
    row_delta: int = 0


def _lesson_effect(sums, received, x, y, scores):
    """Try teaching example i, score example j for every i != j."""
    after = direction(sums[y] + x)
    use = received[y].any(axis=1)
    after[use] = direction(after[use] + received[y[use]])
    n = len(y)
    trial = np.broadcast_to(scores, (n, n, N)).copy()
    trial[np.arange(n), :, y] = after.astype(float) @ x.T
    hit = trial.argmax(axis=2) == y
    before = int((scores.argmax(axis=1) == y).sum())
    return int(hit.sum() - hit.trace()) - (n - 1) * before


def tariff(decision, price):
    return price * (int(decision.checked) + 4 * (decision.action != 'none'))


def decide(arm, price, step, lag, sums, received, x, y, inspect):
    """The callback is the sole channel for looking at an offer before buying."""
    if (arm not in ARMS or type(price) is not int or price not in (1, 4)
            or type(step) is not int or step not in range(N)
            or type(lag) is not int or lag not in (0, 3)
            or sums.ndim != 2 or sums.shape[0] != N or not 1 <= sums.shape[1] <= 2048
            or sums.dtype != np.int64 or sums.min() < 0 or sums.max() > 10240
            or received.shape != sums.shape or received.dtype != np.int64
            or received.min() < 0 or received.max() > 1024 or received[step:].any()
            or x.shape != (len(y), sums.shape[1]) or x.dtype != np.int64
            or y.ndim != 1 or y.dtype != np.int64 or len(y) not in range(0, step*N+1, N)
            or np.any((y < 0) | (y >= N)) or np.any((x < 0) | (x > 1024))
            or not x.any(axis=1).all() or not sums.any(axis=1).all()):
        raise ValueError('invalid KA history or terms')

    if arm in ('none', 'lesson', 'row'):
        return Decision(arm)
    if arm == 'nearest':
        nearest = (direction(sums).astype(float) @ inspect()).argmax()
        return Decision('row' if nearest == step else 'lesson', True)
    n = len(y)
    if not n:
        return Decision('lesson' if step + lag < N else 'none')
    current = head(sums, received)
    scores = x.astype(float) @ current.T
    pairs = n * (n - 1)
    delta = _lesson_effect(sums, received, x, y, scores)
    # Common denominator n*(n-1). The assessment is already spent at choice time.
    price_scaled = 4 * price * pairs
    lesson = delta * max(0, N - step - lag) * (2 * N) * 16 - price_scaled
    action = 'lesson' if lesson > 0 else 'none'
    if arm == 'double' and n // N not in (1, 2, 4):
        return Decision(action, pairs=pairs, lesson_delta=delta)
    mixed = direction(current[step] + inspect())
    old = int((scores.argmax(axis=1) == y).sum())
    scores[:, step] = x.astype(float) @ mixed
    change = int((scores.argmax(axis=1) == y).sum()) - old
    row = change * (N - step) * (2 * N) * 16 * (n - 1) - price_scaled
    if row > max(0, lesson):
        action = 'row'
    return Decision(action, True, pairs, n, delta, change)
