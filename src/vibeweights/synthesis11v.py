"""Find a common nonlinear feature across anonymous numerical observations."""
import numpy as np

from .school10 import require


def operations(width):
    yield ('zero', 0, 0)
    for i in range(width):
        for j in range(width):
            if i != j:
                yield ('positive', i, j)
                yield ('indicator', i, j)
            if i <= j:
                yield ('product', i, j)
                yield ('absolute', i, j)


def transform(x, node):
    op, i, j = node
    a, b = x[:, i], x[:, j]
    return {'zero': lambda: np.zeros(len(x)), 'positive': lambda: np.maximum(a-b, 0),
            'absolute': lambda: np.abs(a-b), 'indicator': lambda: (a >= b).astype(float),
            'product': lambda: a*b}[op]()


def design(x, node):
    return np.column_stack((np.ones(len(x)), x, transform(x, node)))


def readout(x, y, node):
    weights = np.linalg.lstsq(design(x, node), y, rcond=None)[0]
    # Remove numerical noise around zero and at integer decision boundaries.
    return np.round(weights, 10)


def discover(training, validation, generate=operations):
    x, y = training
    u, v = validation
    require(len(x) > 0 and len(u) > 0 and y.ndim == v.ndim == 2 and
            len(x) == len(y) and len(u) == len(v) and y.shape[1] == v.shape[1] and
            x.shape[1] == u.shape[1], 'inconsistent observations')
    best = None
    for n, node in enumerate(generate(x.shape[1]), 1):
        weights = readout(x, y, node)
        error = np.mean((design(u, node) @ weights-v)**2)
        rank = round(float(error), 9), int(np.count_nonzero(weights)), n
        if best is None or rank < best[0]:
            best = rank, node, weights
    require(best is not None, 'empty library')
    return dict(feature=best[1], weights=best[2].tolist(), checked=n,
                validation=best[0][0], terms=best[0][1])
