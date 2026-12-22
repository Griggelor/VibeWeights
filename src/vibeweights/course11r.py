"""A private training stream with stable pair IDs, optional replay and widening."""
import json

import numpy as np

from .neural11r import Model
from .school10 import digest, encode, require

ARMS = ('raw', 'center', 'free', 'pair', 'aux', 'replay', 'grow')
PAIRED = ('pair', 'aux', 'replay', 'grow')


def widen(net, seed, extra=4):
    """Preserve old activations, outputs, moments and ages, then allow new paths."""
    old = net.width
    expanded = Model(seed, net.learn, old+extra)
    expanded.step = net.step
    expanded.params['w2'][old:, :old] = 0.
    for name in ('wa', 'wc'):
        expanded.params[name][old:, :] = 0.
    for field in ('params', 'm', 'v'):
        for name, value in getattr(net, field).items():
            region = tuple(slice(0, n) for n in value.shape)
            getattr(expanded, field)[name][region] = value
    return expanded


def inputs(x, norm, centered=False):
    x = np.asarray(x, dtype=float)
    if not centered:
        return (x-norm[0])/norm[1]
    result = (x-norm[0])/norm[1]
    fields = [0, 1, 2, 5, 6]
    z = x[:, fields]
    result[:, fields] = (z-z.mean(axis=1, keepdims=True))/norm[1][fields]
    return result


def schedule(seed, phase, replay, omit=None):
    rng = np.random.default_rng([seed, phase, 10])
    past = np.random.default_rng([seed, phase, 20])
    for epoch in range(4):
        for ids in (rng.permutation(512)+512*phase).reshape(-1, 16):
            if replay and phase:
                ids[:4] = past.integers(0, phase*512, 4)
            if omit is not None:
                ids = ids[ids != omit]
            yield epoch, (2*ids[:, None]+[0, 1]).ravel()


def advance(net, arm, seed, phase, data, omit=None):
    x, y, a = data
    used = hits = 0
    for epoch, indexes in schedule(seed, phase, arm == 'replay', omit):
        if arm == 'grow' and epoch == 3:
            hits += int(((net.predict(x[indexes]) >= .5) == y[indexes]).all(axis=1).sum())
        net.train(x[indexes], y[indexes], a[indexes], strength=.3 if arm == 'aux' else 0.,
                  pair=1. if arm in PAIRED else 0.)
        used += len(indexes)
    if arm == 'grow' and hits < .90*1024:
        previous = net.predict(x[indexes])
        net = widen(net, [seed, phase, 30])
        require(np.allclose(previous, net.predict(x[indexes]), atol=1e-12, rtol=0), 'growth drift')
    require(net.step == 128*(phase+1), 'unmatched update count')
    if omit is None:
        require(used == 4096, 'unmatched slots')
    return net, used


def save(net, identity):
    payload = encode([identity, net.state()])
    return payload, digest(payload)


def load(payload, receipt, identity):
    require(digest(payload) == receipt, 'altered snapshot')
    recorded, state = json.loads(payload)
    require(recorded == identity, 'foreign or stale snapshot')
    return Model.restore(state)
