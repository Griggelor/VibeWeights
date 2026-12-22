"""Private online hypotheses. No task identity, oracle or access to exam data."""
import random

import numpy as np

from .course11r import inputs
from .invent11t import committee, select
from .school10 import require


def extensions(seed, train, labels, query, widths=(16, 48)):
    """Fit new nonlinear readouts using confirmed experience only."""
    for width in widths:
        rng = np.random.default_rng([seed, width])
        w = rng.normal(size=(train.shape[1], width))
        bias = rng.normal(size=width)

        def features(x):
            return np.column_stack((np.ones(len(x)), x, np.tanh(x @ w + bias)))

        a = features(train)
        coef = np.linalg.solve(a.T @ a + np.eye(a.shape[1]), a.T @ (labels-.5))
        yield np.clip(.5 + features(query) @ coef, 0., 1.)


def predict(xs, models, net, methods, norm, records, seed, expand):
    z = inputs(xs, norm)
    columns = [m.predict(z) for m in [*models, net]]
    for method in methods:
        results = [method.step(x[:5]+x[-1:]) for x in xs]
        columns.append([(int(v >= x[-1]), int(bit))
                        for x, (v, bit) in zip(xs, results, strict=True)])
    if expand:
        data, y, _ = zip(*records)
        columns.extend(extensions(seed, inputs(data, norm), np.array(y), z))
    return np.stack(columns, axis=1)


def choose(key, mode, votes, previous, count=16, size=5):
    """New arrivals first forecast a batch before competing for a seat."""
    past, y = previous
    ids = committee(past, y, size)
    if mode in ('random', 'external'):
        return random.Random(key).sample(range(len(votes)), count), ids
    if mode == 'disagree':
        p = (votes >= .5).mean(axis=1)
        return np.argsort(-(p*(1-p)).sum(axis=(1, 2)), kind='stable')[:count].tolist(), ids
    return select(votes, ids, count=count, explore=mode != 'no_explore'), ids


def observe(records, forecasts, xs, labels, child):
    """Record forecasts made before seeing this batch, including unanimous misses."""
    y = np.asarray(labels)
    bits = forecasts >= .5
    require(bits.shape == (len(xs), forecasts.shape[1], 2) and y.shape == (len(xs), 2),
            'wrong forecast dimensions')
    unanimous = (bits == bits[:, :1]).all(axis=(1, 2))
    wrong = (bits[:, child] != y).any(axis=1)
    records.extend((x, label, bool(err)) for x, label, err in zip(xs, labels, wrong, strict=True))
    return int(unanimous.sum()), int((unanimous & wrong).sum())
