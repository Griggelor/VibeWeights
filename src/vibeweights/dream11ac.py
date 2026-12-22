"""Provisional shared representation for two sequential private paths.

The teacher is the frozen repertoire, not ground truth. The caller must guard
and independently confirm a proposal before any use. Originals are untouched.
"""
import numpy as np
from .development11ab import apply, predict
from .school10 import require


def design(hidden, x):
    return np.column_stack((np.ones(len(x)), x, hidden))


def propose(hidden, x, paths):
    require(len(paths) >= 2, 'two private paths required')
    _, p = predict(hidden, x, paths)
    y = p[:, 2:]
    centered = y-y.mean(axis=0)
    norm = np.linalg.norm(centered, axis=0)
    corr = abs(centered.T @ centered)/(norm[:, None]*norm[None, :]+1.e-12)
    i, j = np.triu_indices(len(paths), 1)
    k = int(np.argmax(corr[i, j].round(12)))
    pair = [int(i[k]), int(j[k])]
    z = design(hidden, x)
    # Reduced-rank regression: a common learned scalar and two output heads.
    coef = np.linalg.lstsq(z, y[:, pair], rcond=1.e-8)[0]
    u, s, vt = np.linalg.svd(coef, full_matrices=False)
    sign = -1 if vt[0, 0] < 0 else 1
    return dict(pair=pair, shared=(sign*u[:, 0]*s[0]).round(10).tolist(),
                heads=(sign*vt[0]).round(10).tolist())


def forward(hidden, x, paths, proposal):
    z = design(hidden, x) @ np.asarray(proposal['shared'])
    shared = np.asarray(proposal['heads'])
    s = hidden
    for i, path in enumerate(paths):
        if i in proposal['pair']:
            p = np.clip(z*shared[proposal['pair'].index(i)], 0., 1.)
        else:
            p = apply(path, s, x, hidden.shape[1])
        s = np.column_stack((s, 2*p-1))
    return (s[:, hidden.shape[1]-2:]+1)/2


def select(original, candidate, random_order, n=8):
    require(len(original) == len(candidate) == len(random_order) and n <= len(original), 'bad probes')
    return {'sensitive': np.argsort(-abs(original-candidate).round(12), kind='stable')[:n].tolist(),
            'random': [int(i) for i in random_order[:n]]}


def losses(original, candidate, labels):
    old = (np.asarray(original) >= .5) == labels
    new = (np.asarray(candidate) >= .5) == labels
    return old & ~new, ~old & new
