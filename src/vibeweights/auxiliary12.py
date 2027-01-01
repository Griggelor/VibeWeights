"""Small shared MLP control. Inner features are training targets only.

500 full-batch Adam updates (lr .01, betas .9/.999, epsilon 1e-8).
Mean Huber loss (delta 1) on y/10, optionally plus .1 times the mean
squared error across all examples and all 192 feature targets / 127.
The two output heads use identity activations. Only the scalar head survives.
"""
import math
from numbers import Integral


def _check(values, size, low, high):
    if (not hasattr(values, '__len__') or len(values) != size
            or any(isinstance(v, bool) or not isinstance(v, Integral)
                   or not low <= v <= high for v in values)):
        raise ValueError(f'expected {size} integers in [{low}, {high}]')


def train(xs, ys, features=None, seed=0):
    """Fit a 3→32 tanh network and export only JSON-ready inference weights."""
    import numpy as np

    n = len(xs)
    if n == 0:
        raise ValueError('empty training set')
    for row in xs:
        _check(row, 3, 0, 9)
    _check(ys, n, 0, 999)
    if features is not None:
        if len(features) != n:
            raise ValueError('one feature vector per example required')
        for row in features:
            _check(row, 192, -127, 127)
        targets = np.asarray(features, dtype=float) / 127

    x = (np.asarray(xs, dtype=float) - 4.5) / 4.5
    y = np.asarray(ys, dtype=float) / 10
    rng = np.random.default_rng(seed)
    width = 1 if features is None else 193

    # Biases in the last column. Generate the scalar head before any optional
    # parameters so its initialization is identical with and without features.
    hidden = np.zeros((32, 4))
    hidden[:, :3] = rng.normal(size=(32, 3)) / math.sqrt(3)
    heads = np.zeros((width, 33))
    heads[0, :32] = rng.normal(size=32) / math.sqrt(32)
    if features is not None:
        heads[1:, :32] = rng.normal(size=(192, 32)) / math.sqrt(32)

    first = [np.zeros_like(p) for p in (hidden, heads)]
    second = [np.zeros_like(p) for p in (hidden, heads)]
    for t in range(1, 501):
        h = np.tanh(x @ hidden[:, :3].T + hidden[:, 3])
        error = h @ heads[:, :32].T + heads[:, 32]
        error[:, 0] = np.clip(error[:, 0] - y, -1, 1) / n
        if features is not None:
            error[:, 1:] = (error[:, 1:] - targets) * (.2 / targets.size)

        dh = (error @ heads[:, :32]) * (1 - h*h)
        grad_hidden = np.column_stack((dh.T @ x, dh.sum(axis=0)))
        grad_heads = np.column_stack((error.T @ h, error.sum(axis=0)))
        for p, g, m, v in zip((hidden, heads), (grad_hidden, grad_heads), first, second):
            m *= .9
            m += .1*g
            v *= .999
            v += .001*g*g
            p -= .01 * (m / (1 - .9**t)) / (np.sqrt(v / (1 - .999**t)) + 1e-8)
    return dict(hidden=hidden.tolist(), output=heads[0].tolist())


def predict(model, x):
    """Evaluate one example using the standard library only, without clipping."""
    _check(x, 3, 0, 9)
    if type(model) is not dict or set(model) != {'hidden', 'output'}:
        raise ValueError('invalid scalar model')
    hidden, output = model['hidden'], model['output']
    if (type(hidden) is not list or len(hidden) != 32
            or any(type(row) is not list or len(row) != 4 for row in hidden)
            or type(output) is not list or len(output) != 33
            or any(type(v) not in (int, float) or not math.isfinite(v)
                   for row in (*hidden, output) for v in row)):
        raise ValueError('invalid scalar weights')
    a, b, c = ((float(v) - 4.5) / 4.5 for v in x)
    h = (math.tanh(i*a + j*b + k*c + bias) for i, j, k, bias in hidden)
    return round(10 * (sum(w*z for w, z in zip(output, h)) + output[-1]))
