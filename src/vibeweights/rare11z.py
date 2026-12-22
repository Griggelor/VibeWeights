"""Query selection and replay for a concealed exception experiment.

This module receives observations only. The law and examination categories live
in the host; predictions and representations are never substituted for labels.
"""
import numpy as np
from .features11y import Library, collisions
from .growth11x import logistic
from .neural11q import Network
from .school10 import require


def select(x, base, seed, mode, n=32):
    x = np.asarray(x, dtype=float)
    require(x.ndim == 2 and np.isfinite(x).all() and len(x) >= n and n > 0 and n % 2 == 0, 'bad pool')
    p = base.predict(x)
    h = base._forward(x)[1]
    require(p.ndim == 2 and len(p) == len(x) and np.isfinite(p).all(), 'bad predictions')
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(x))
    if mode == 'random':
        ids = order[:n].tolist()
    elif mode == 'discrimination':
        ids = sorted(order, key=lambda i: -float(np.ptp(p[i])))[:n]
    elif mode == 'agreement':
        ids = sorted(order, key=lambda i: (not np.all((p[i] >= .5) == (p[i, 0] >= .5)),
                                               float(np.abs(2*p[i]-1).mean())))[:n]
    elif mode == 'collision':
        ids = collisions(h, x, n//2)
    else:
        raise ValueError('unknown query strategy')
    require(len(ids) == n and len(set(ids)) == n, 'invalid query')
    return list(map(int, ids)), p, h


def fit(base, x, y, conflict_growth):
    """Recompute all dependent weights from current confirmed observations."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    require(x.ndim == 2 and len(x) >= 2 and y.shape == (len(x),)
            and np.isfinite(x).all() and np.isin(y, [0, 1]).all(), 'bad evidence')
    rep = Library(base)
    _, h, _ = rep.inputs(x)
    output = dict(kind='output', weight=logistic(h, y))
    pp = Network._sigmoid(h @ output['weight'])
    error = float(np.mean((pp-y)**2))
    # Only a confirmed differing label for the same old representation counts.
    i, j = np.nonzero(np.triu(y[:, None] != y[None, :], 1))
    conflict = bool(np.any(np.max(np.abs(h[i]-h[j]), axis=1) < 1.e-9))
    expanded = error >= .055 or (conflict_growth and conflict)
    paths = [output]
    selected = 0
    if expanded:
        center, scale = x.mean(axis=0), np.maximum(x.std(axis=0), 1.e-6)
        design = np.column_stack((h, (x-center)/scale))
        bridge = dict(kind='bridge', weight=logistic(design, y), center=center, scale=scale)
        paths.append(bridge)
        losses = [error, float(np.mean((Network._sigmoid(design @ bridge['weight'])-y)**2))]
        selected = int(losses[1] + .005 < losses[0])
    return dict(paths=rep.__class__(base, paths).state(), selected=selected, error=error,
                conflict=conflict, expanded=expanded, used=bool(selected))


def predict(base, state, x):
    rep = Library.restore(base, state['paths'])
    return rep.predict(x)[:, 2+state['selected']]
