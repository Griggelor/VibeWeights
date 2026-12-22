"""Unlabeled counterfactual pool generation and consensus coverage queries."""
import numpy as np
from .school10 import require
from .inquiry11x import choose, questions as previous_questions


def probe_pool(x, key, valid=None):
    """Keep half the offers and propose distinct coordinate interventions.

    ``valid`` is a host partition guard, not a source of labels. Failed
    proposals fall back to unused original offers after a bounded search.
    """
    x = np.asarray(x)
    require(x.ndim == 2 and len(x) > 0 and x.shape[1] > 0
            and np.isfinite(x).all(), 'invalid pool')
    originals = [tuple(row.tolist()) for row in x]
    require(len(set(originals)) == len(x), 'duplicate input offers')
    require(valid is None or all(valid(row) for row in originals), 'invalid input offer')
    rng = np.random.default_rng(key)
    count = len(x) // 2
    rows = originals[:len(x)-count]
    seen = set(rows)
    for i in range(count * 32):
        if len(rows) == len(x):
            break
        row = list(originals[int(rng.integers(len(x)))])
        j = i % x.shape[1]
        row[j] = (x[:, j].min() if (i // x.shape[1]) % 2 == 0 else x[:, j].max()).item()
        candidate = tuple(row)
        if candidate not in seen and (valid is None or valid(candidate)):
            rows.append(candidate)
            seen.add(candidate)
    for row in originals:
        if len(rows) == len(x):
            break
        if row not in seen:
            rows.append(row)
            seen.add(row)
    return np.asarray(rows, dtype=x.dtype)


def questions(x, predict, key, mode, n=12):
    """Return indices, votes and count of unanimous cases, as in PT11X."""
    if mode != 'probe':
        return previous_questions(x, predict, key, mode, n)
    x = np.asarray(x, dtype=float)
    require(x.ndim == 2 and np.isfinite(x).all() and 0 < n <= len(x), 'bad inquiry')
    p = np.asarray(predict(x))
    require(p.ndim == 2 and p.shape[0] == len(x) and p.shape[1] > 0
            and np.isfinite(p).all(), 'invalid predictions')
    bits = p >= .5
    agree = np.all(bits == bits[:, :1], axis=1)
    scale = np.ptp(x, axis=0)
    z = (x - x.min(axis=0)) / np.where(scale > 0, scale, 1.)
    shuffled = np.random.default_rng(key).permutation(len(x)).tolist()
    ids, nearest = [], np.ones(len(x))
    for _ in range(n):
        available = [i for i in shuffled if i not in ids]
        i = max(available, key=lambda k: (int(agree[k]), float(nearest[k])))
        ids.append(i)
        nearest = np.minimum(nearest, np.linalg.norm(z-z[i], axis=1))
    return ids, p, int(agree[ids].sum())
