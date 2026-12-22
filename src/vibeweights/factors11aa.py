"""Estimate a binary mixture from outcomes with shared word and context weights."""
import numpy as np
from .school10 import require


def start(kind, nc, nv, seed):
    rng = np.random.default_rng(seed)
    require(kind in ('table', 'shared', 'wide', 'bias'), 'invalid representation')
    d = 4 if kind == 'wide' else 1
    shapes = {'table': [(nc, 1), (1, nv), (nc, nv)], 'bias': [(1, 1)]}
    parts = shapes.get(kind, [(nc, d), (nv, d)])
    return dict(kind=kind, step=0, arrays=[(np.zeros(s) if kind in shapes else
                rng.normal(0, .15, s)).tolist() for s in parts])


def logits(kind, a):
    if kind == 'bias':
        return a[0]
    if kind == 'table':
        return sum(a)
    return a[0] @ a[1].T


def fit(state, c, v, likelihood, steps):
    """Fixed batch updates, no method annotation. Each row has two likelihoods."""
    a = [np.asarray(part, float) for part in state['arrays']]
    kind = state['kind']
    require(0 <= state['step'] <= steps and len(c) == len(v) == len(likelihood)
            and likelihood.shape[1] == 2 and np.all((likelihood > 0) & (likelihood <= 1)),
            'invalid evidence')
    if kind == 'bias':
        c = v = np.zeros_like(c)
    for _ in range(state['step'], steps):
        z = logits(kind, a)
        p = 1/(1+np.exp(-np.clip(z[c, v], -25, 25)))
        left, right = likelihood.T
        residual = p*(1-p)*(right-left)/((1-p)*left+p*right)
        grad = np.zeros_like(z)
        np.add.at(grad, (c, v), residual/len(c))
        if kind == 'table':
            change = [grad.sum(axis=1, keepdims=True), grad.sum(axis=0, keepdims=True), grad]
        elif kind == 'bias':
            change = [grad]
        else:
            change = [grad @ a[1], grad.T @ a[0]]
        a = [u+1.5*(g-.0003*u) for u, g in zip(a, change)]
    return dict(kind=kind, step=steps, arrays=[part.tolist() for part in a])


def choose(state, c, v):
    z = logits(state['kind'], [np.asarray(part) for part in state['arrays']])
    if state['kind'] == 'bias':
        c = v = 0
    return int(z[c, v] >= 0)
