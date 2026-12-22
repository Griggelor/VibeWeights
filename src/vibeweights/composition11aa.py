"""Append-only proposals on anonymous signs and on trainable continuous inputs."""
import numpy as np
from .growth11x import logistic
from .novel11z import fit, predict
from .neural11q import Network
from .school10 import require

METHODS = ('single', 'pair', 'short', 'long', 'expert')


def expand(s, z):
    """Interactions of one or more binary observations with new coordinates."""
    parts = [np.ones(len(s))]
    for column in s.T:
        parts += [column*p for p in list(parts)]
    a = np.column_stack(parts)
    return np.column_stack([a]+[a*c[:, None] for c in z.T])


def shortlist(signs, z, y, limit=12):
    """Screen every singleton and pair by training residual moments only."""
    s = np.asarray(signs, float)
    require(s.ndim == 2 and len(s) == len(y) == len(z) and np.isin(s, [-1, 1]).all()
            and limit > 0 and s.shape[1] >= 2, 'invalid signals')
    residual = y-y.mean()
    moments = [residual]+[residual*v for v in z.T]
    one = np.max([abs(v @ s) for v in moments], axis=0)
    two = np.max([abs((s.T*v) @ s) for v in moments], axis=0)
    i, j = np.triu_indices(len(one), 1)
    ranks = np.argsort(-one.round(10), kind='stable')[:limit]
    synergy = two[i, j]+.25*(one[i]+one[j])
    top = np.argsort(-synergy.round(10), kind='stable')[:limit]
    return [[int(k)] for k in ranks], [[int(i[k]), int(j[k])] for k in top]


def evaluate(path, signals, inputs):
    ids, mode = path['ids'], path['kind']
    require(mode in METHODS and len(set(ids)) == len(ids) and
            all(type(i) is int and 0 <= i < signals.shape[1] for i in ids), 'invalid dependency')
    if mode in ('single', 'pair'):
        require(len(ids) == (1 if mode == 'single' else 2), 'bad arity')
        x = expand(np.where(signals[:, ids] >= 0, 1., -1.), inputs[:, -2:])
        return Network._sigmoid(x @ path['weights'])
    x = np.column_stack((inputs, signals[:, ids]))
    return predict(path['model'], x)


def proposals(signals, inputs, y, seed, modes):
    """No answer from validation or exam is used to screen, train or sort."""
    require(len(signals) == len(inputs) == len(y) and np.isin(y, [0, 1]).all()
            and set(modes) <= set(METHODS), 'invalid training data')
    rng = np.random.default_rng(seed)
    order = rng.permutation(signals.shape[1])
    options = []
    if set(modes).intersection(('single', 'pair')):
        s = np.where(signals[:, order] >= 0, 1., -1.)
        for kind, choices in zip(METHODS[:2], shortlist(s, inputs[:, -2:], y)):
            if kind in modes:
                for choice in choices:
                    design = expand(s[:, choice], inputs[:, -2:])
                    options.append(dict(kind=kind, ids=order[choice].tolist(),
                                        weights=logistic(design, y).tolist()))
    if set(modes).intersection(('short', 'long')):
        x = np.column_stack((inputs, signals[:, order]))
        model = fit(x, y, seed, True, 60)
        if 'short' in modes:
            options.append(dict(kind='short', ids=order.tolist(), model=model))
        if 'long' in modes:
            options.append(dict(kind='long', ids=order.tolist(),
                                model=fit(x, y, seed, True, 360, model)))
    if 'expert' in modes:
        options.append(dict(kind='expert', ids=[], model=fit(inputs, y, seed, True, 360)))
    return options


def initial(base, x):
    a = x[:, :7]
    h1, h2, aux, _, logits = base._forward(a)
    return np.column_stack((h1, h2, np.tanh(aux), 2*Network._sigmoid(logits)-1))


def forward(initial_signals, inputs, paths):
    """Past predictors remain usable, including any earlier composite."""
    signals = initial_signals
    for path in paths:
        signals = np.column_stack((signals, 2*evaluate(path, signals, inputs)-1))
    return signals, (signals[:, initial_signals.shape[1]-2:]+1)/2


def bytes_used(paths):
    count = 0
    for p in paths:
        count += len(p['ids'])+len(p.get('weights', []))
        if 'model' in p:
            count += sum(np.size(v) for k, v in p['model'].items() if k not in ('step', 'nonlinear'))
    return int(8*count)
