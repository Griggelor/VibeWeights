"""Private example-driven correction for a confirmed local disagreement.

The learner sees only features, baseline decisions and confirmed binary answers.
Thresholds are midpoints of observed values, never host constants. The final gate
is selected on training answers and admitted only by a separate confirmation set.
"""
import numpy as np


def propose(x, baseline, y):
    x, baseline, y = np.asarray(x, float), np.asarray(baseline, int), np.asarray(y, int)
    if x.ndim != 2 or baseline.shape != (len(x),) or y.shape != (len(x),):
        raise ValueError('incompatible observations')
    if not np.isfinite(x).all() or not np.isin(y, [0, 1]).all() or not np.isin(baseline, [0, 1]).all():
        raise ValueError('invalid observations')
    wrong = baseline != y
    if not wrong.any():
        return None
    # Score the actual change in accuracy, with no labels exposed as features.
    best = None
    for col in range(x.shape[1]):
        values = np.unique(x[:, col])
        for a, b in zip(values[:-1], values[1:]):
            threshold = float((a+b)/2)
            for direction in (1, -1):
                mask = x[:, col] >= threshold if direction == 1 else x[:, col] < threshold
                gain = int(np.sum(wrong & mask) - np.sum(~wrong & mask))
                if mask.sum() < 2 or mask.sum() > len(x)*.75:
                    continue
                candidate = (gain, -int(mask.sum()), col, -threshold, direction)
                if best is None or candidate > best[0]:
                    best = (candidate, dict(column=col, threshold=threshold, direction=direction, train_gain=gain))
    return best[1] if best and best[0][0] > 0 else None


def mask(state, x):
    if state is None:
        return np.zeros(len(x), dtype=bool)
    values = np.asarray(x)[:, state['column']]
    return values >= state['threshold'] if state['direction'] == 1 else values < state['threshold']


def confirm(candidate, x, baseline, y, minimum=2):
    """No fitting or candidate revision on the independent confirmation labels."""
    if candidate is None:
        return None
    baseline, y = np.asarray(baseline, int), np.asarray(y, int)
    selected = mask(candidate, x)
    gain = int(np.sum(selected & (baseline != y)) - np.sum(selected & (baseline == y)))
    if gain < minimum:
        return None
    return dict(candidate, confirmation_gain=gain)


def predict(state, x, baseline):
    return np.asarray(baseline, int) ^ mask(state, x).astype(int)


def choose(pool, candidate, rng, n):
    """Select equal numbers near each inferred boundary, without answers."""
    if candidate is None:
        return rng.permutation(len(pool))[:n].tolist()
    v = np.asarray(pool)[:, candidate['column']]
    dist = np.abs(v-candidate['threshold'])
    sides = (v < candidate['threshold'], v >= candidate['threshold'])
    tie = rng.permutation(len(v))
    rank = np.empty(len(v), int); rank[tie] = np.arange(len(v))
    chosen = []
    for side in sides:
        ids = np.flatnonzero(side)
        ids = sorted(ids, key=lambda i: (dist[i], rank[i]))
        chosen.extend(ids[:n//2])
    used = set(chosen)
    chosen.extend(i for i in sorted(range(len(v)), key=lambda i: (dist[i], rank[i])) if i not in used and len(chosen) < n)
    return list(map(int, chosen))
