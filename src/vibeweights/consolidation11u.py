"""One private network. Context comes only from previously confirmed examples."""
from copy import deepcopy

import numpy as np

from .course11r import widen
from .neural11q import Network
from .school10 import require


def attach(parent, seed, extra=8):
    """Fold the old input projection into layer one. New paths start silent."""
    source = widen(parent, [seed, 81], extra) if extra else parent
    dim = source.n_inputs
    net = Network(dim+2*(dim+1), source.n_aux, seed, width=source.width)
    for name in net.params:
        if name == 'w1':
            net.params[name][:dim] = source.params['projection'] @ source.params[name]
            net.params[name][dim:] = 0.
        else:
            net.params[name][:] = source.params[name]
    return net


def features(x, history):
    """Generic correlations between past inputs (including offset) and each answer."""
    context = np.zeros(2*(x.shape[1]+1))
    if history:
        a, b = map(np.concatenate, zip(*history))
        require(a.shape[0] == b.shape[0] and b.shape[1] == 2, 'invalid context')
        context = (np.column_stack((a, np.ones(len(a)))).T @ (2*b-1)).ravel()/len(a)
    return np.column_stack((x, np.broadcast_to(context, (len(x), len(context)))))


def teach(net, xy):
    x, y = xy
    net.train(x, y, np.zeros_like(y), lr=.002)


def study(net, xy, history, journal, mode, seed, index):
    """Two steps on the current block and two equally sized rehearsal steps."""
    require(mode in ('own', 'labels', 'recent', 'blind', 'narrow'), 'unknown practice')
    x, y = xy
    z = features(x, history if mode != 'blind' else [])
    predicted = net.predict(z)
    correct = ((predicted >= .5) == y).all(axis=1)
    target = y.astype(float)
    if mode != 'labels':
        target[correct] = .8*y[correct]+.2*predicted[correct]
    for _ in range(2):
        teach(net, (z, y))
    if journal and mode != 'recent':
        rng = np.random.default_rng([seed, index, 91])
        for pick in rng.integers(len(journal), size=2):
            teach(net, journal[pick])
    else:
        for _ in range(2):
            teach(net, (z, y))
    if mode != 'recent':
        journal.append((z, target))
    history[:] = (history+[xy])[-2:]
    return int(correct.sum())


def revert(net, initial, width, group):
    """Intervene on one parameter family, preserving all other learned values."""
    require(group in ('context', 'hidden', 'output', 'new', 'all'), 'unknown reset')
    child = deepcopy(net)
    for k, v in child.params.items():
        old = initial.params[k]
        if group == 'all' or (group == 'output' and k not in ('w1', 'w2', 'b1', 'b2')):
            v[:] = old
        elif group == 'context' and k == 'w1':
            v[7:] = old[7:]
        elif group == 'hidden':
            if k in ('w2', 'b1', 'b2'):
                v[:] = old
            elif k == 'w1':
                v[:7] = old[:7]
        elif group == 'new':
            if k in ('w1', 'w2'):
                v[:, width:] = old[:, width:]
            if k in ('b1', 'b2', 'w2', 'wa', 'wc'):
                v[width:] = old[width:]
    return child
