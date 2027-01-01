"""Small ridge-trained binary experts with standalone standard-library inference.

Inputs are six-character binary strings. Models are JSON-compatible dictionaries;
positive scores predict one. The hidden expert adds learned pair interactions.
"""

import math


def _input(x):
    if not isinstance(x, str) or len(x) != 6 or any(c not in '01' for c in x):
        raise ValueError('x must be a six-character binary string')
    return [1.0 if c == '1' else -1.0 for c in x]


def _features(x, kind):
    bits = _input(x)
    if kind == 'hidden':
        return bits + [bits[i] * bits[j] for i in range(6) for j in range(i + 1, 6)]
    return bits


def fit(rows, kind):
    """Fit a deterministic regularized least-squares classifier from (x, y) rows."""
    if kind not in ('linear', 'hidden'):
        raise ValueError('unknown expert kind')
    if not isinstance(rows, (list, tuple)) or not rows:
        raise ValueError('rows must be a nonempty sequence')
    clean = []
    for row in rows:
        if not isinstance(row, (list, tuple)) or len(row) != 2:
            raise ValueError('each row must contain x and y')
        x, y = row
        _input(x)
        if type(y) is not int or y not in (0, 1):
            raise ValueError('y must be 0 or 1')
        clean.append((x, y))
    # Sorting makes floating-point accumulation independent of example order.
    clean.sort()
    import numpy as np
    a = np.asarray([_features(x, kind) for x, _ in clean], dtype=float)
    y = np.asarray([2 * label - 1 for _, label in clean], dtype=float)
    # Centering leaves the intercept unpenalized and retains constant-label fits.
    mean = a.mean(axis=0)
    target = y.mean()
    a = a - mean
    y = y - target
    ridge = 2.0
    if a.shape[0] < a.shape[1]:
        weights = a.T @ np.linalg.solve(a @ a.T + ridge * np.eye(a.shape[0]), y)
    else:
        weights = np.linalg.solve(a.T @ a + ridge * np.eye(a.shape[1]), a.T @ y)
    bias = target - mean @ weights
    def portable(value):
        return round(float(value), 12) or 0.0
    return {'kind': kind, 'bias': portable(bias), 'weights': [portable(v) for v in weights]}


def valid(model):
    """Return whether model is a bounded, finite, JSON-compatible expert."""
    if not isinstance(model, dict) or set(model) != {'kind', 'bias', 'weights'}:
        return False
    kind = model['kind']
    if kind not in ('linear', 'hidden'):
        return False
    weights = model['weights']
    if not isinstance(weights, list) or len(weights) != (6 if kind == 'linear' else 21):
        return False
    def number(v):
        return type(v) in (int, float) and abs(v) <= 1e100 and math.isfinite(v)
    return number(model['bias']) and all(number(v) for v in weights)


def score(model, x):
    """Return a finite signed score; strictly positive predicts class one."""
    if not valid(model):
        raise ValueError('invalid model')
    return float(model['bias'] + sum(w * v for w, v in zip(model['weights'], _features(x, model['kind']))))
