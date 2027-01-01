"""Deterministic consensus learning for one integer affine neuron.

Sampled proposals are approximate. Only exact integer predictions earn votes.
A successful fit alone says nothing about identifiability or held-out accuracy.
"""
from functools import lru_cache
from itertools import combinations
from math import isfinite

import numpy as np


def _ints(row, size):
    if (not isinstance(row, (tuple, list, np.ndarray)) or len(row) != size
            or any(type(v) is not int and not isinstance(v, np.integer) for v in row)):
        raise ValueError(f"expected {size} integers")
    return tuple(map(int, row))


def predict(coeff, x):
    """Apply the learned coefficients with unbounded Python integer arithmetic."""
    bias, a, b, c = _ints(coeff, 4)
    i, j, k = _ints(x, 3)
    return bias + a*i + b*j + c*k


@lru_cache(maxsize=64)
def _samples(n, width):
    """Distinct rows within a proposal, shared draws across feature subsets."""
    if n == width:
        return np.arange(n)[None, :]
    rng = np.random.default_rng(width)
    # Draw more frequently for wider supports where all-clean draws are rarer.
    draws = rng.integers(n, size=(6 * 2**width, width))
    return draws[(np.diff(np.sort(draws), axis=1) != 0).all(axis=1)]


def _proposals(x, y, start=1):
    for width in range(start, min(len(y), 4) + 1):
        supports = np.array(list(combinations(range(4), width)))
        rows = _samples(len(y), width)
        # Broadcast over supports and draws. Drop singular systems.
        systems = x[rows][:, :, supports].transpose(2, 0, 1, 3)
        s, r = np.nonzero(np.abs(np.linalg.det(systems)) > .5)
        if not len(r):
            continue
        try:
            coeff = np.linalg.solve(systems[s, r], y[rows[r], None])[..., 0]
        except np.linalg.LinAlgError:
            coeff = (np.linalg.pinv(systems[s, r]) @ y[rows[r], None])[..., 0]
        # Bound proposals to exactly representable integers with room for mutation.
        keep = (np.abs(coeff) < 2**52).all(axis=1)
        batch = np.zeros((int(keep.sum()), 4), dtype=np.int64)
        batch[np.arange(len(batch))[:, None], supports[s[keep]]] = np.rint(coeff[keep]).astype(np.int64)
        yield batch


def fit(xs, ys, weights=None):
    """Return (bias, w1, w2, w3) from a nonempty collection of integer examples.

    Grow supports of size one through four, then mutate the winner by unit
    steps, including unused coordinates. Ties prefer fewer active coefficients,
    then smaller L1 norm and finally lexicographic order.
    """
    n = len(xs)
    if not n or len(ys) != n or (weights is not None and len(weights) != n):
        raise ValueError("expected matching, nonempty examples and weights")
    rows = [_ints(x, 3) for x in xs]
    labels = _ints(ys, n)
    if weights is None:
        weights = [1.] * n
    if any(isinstance(v, bool) or not isinstance(v, (int, float, np.integer, np.floating))
           or not isfinite(v) or v <= 0 for v in weights):
        raise ValueError("expected finite positive weights")
    data = sorted(zip(rows, labels, map(float, weights)), key=lambda t: (-t[2], t[0], t[1]))
    x, y, w = zip(*data)
    if max(map(abs, labels)) >= 2**52 or any(abs(v) >= 2**52 for row in rows for v in row):
        raise ValueError("training values must have magnitude below 2**52")
    x = np.column_stack((np.ones(n, dtype=np.int64), x))
    y = np.asarray(y, dtype=np.int64)
    w = np.asarray(w) / max(w)
    pools = list(_proposals(x, y))
    constants = np.zeros((n + 1, 4), dtype=np.int64)
    constants[:n, 0] = y
    pools.append(constants)
    if n > 4 and w[0] != w[-1]:
        # Also try a basis entirely from the highest-confidence rows.
        pools.extend(_proposals(x[:4], y[:4], start=4))
    bound = int(np.abs(x).max()) * 4

    def select(pool):
        if bound * int(np.abs(pool).max()) > np.iinfo(np.int64).max:
            pool = pool.astype(object)
        hits = pool @ x.T == y
        votes = hits.sum(axis=1) if w[0] == w[-1] else np.sum(hits * w, axis=1)
        peers = pool[votes == votes.max()]
        order = np.lexsort((*peers.T[::-1], np.abs(peers).sum(axis=1),
                            np.count_nonzero(peers, axis=1)))
        return peers[order[0]].astype(np.int64)

    best = select(np.vstack(pools))
    steps = np.eye(4, dtype=np.int64)
    for _ in range(4):
        child = select(np.vstack((best, best + steps, best - steps, best * (1 - steps))))
        if np.array_equal(child, best):
            break
        best = child
    return tuple(map(int, best))
