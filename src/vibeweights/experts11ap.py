"""Independent online neural regressors for 32-dimensional sensor states.

An expert is allocated only on its first learning step. Each key has its own
initialization and parameters; prediction and ridge probes never create or train
an expert. Inputs for a particular key must retain the same dimension.
"""
import hashlib

import numpy as np


_HIDDEN = 64
_OUTPUT = 32


def _matrix(x, name):
    a = np.asarray(x, dtype=np.float64)
    if a.ndim not in (1, 2):
        raise ValueError(f'{name} must be a vector or matrix')
    if a.shape[-1] == 0 or not np.isfinite(a).all():
        raise ValueError(f'{name} must have nonempty, finite features')
    return (a[None, :] if a.ndim == 1 else a), a.ndim == 1


class Experts:
    """A deterministic, lazily allocated collection of private experts."""

    def __init__(self, seed):
        self.seed = int(seed)
        self._experts = {}

    def _new(self, key, dim):
        digest = hashlib.sha256((str(self.seed) + ':' + key).encode('utf-8')).digest()
        rng = np.random.default_rng(int.from_bytes(digest[:16], 'big'))
        return {'w': rng.normal(0, 1, (dim, _HIDDEN)),
                'b': np.zeros(_HIDDEN),
                'v': rng.normal(0, 0.08, (_HIDDEN, _OUTPUT)),
                'c': np.zeros(_OUTPUT)}

    def _inputs(self, key, x):
        if not isinstance(key, str):
            raise TypeError('key must be a string')
        a, single = _matrix(x, 'x')
        p = self._experts.get(key)
        if p is not None and a.shape[1] != p['w'].shape[0]:
            raise ValueError('input dimension differs from the expert dimension')
        return a, single, p

    @staticmethod
    def _hidden(p, x):
        # Bounded inputs keep updates stable even for unusually large sensors.
        z = np.clip(x, -5.0, 5.0) / np.sqrt(x.shape[1])
        return np.tanh(z @ p['w'] + p['b'])

    def features(self, key, X):
        """Return frozen hidden activations, or zeros for an absent expert."""
        x, single, p = self._inputs(key, X)
        h = np.zeros((len(x), _HIDDEN)) if p is None else self._hidden(p, x)
        return h[0] if single else h

    def predict(self, key, x):
        """Predict one vector or a matrix of vectors without changing state."""
        a, single, p = self._inputs(key, x)
        out = (np.zeros((len(a), _OUTPUT)) if p is None else
               np.tanh(self._hidden(p, a) @ p['v'] + p['c']))
        return out[0] if single else out

    def learn(self, key, x, y, mode='live'):
        """Take one bounded SGD step; fixed freezes the output layer."""
        if mode not in ('live', 'slow', 'fixed'):
            raise ValueError('mode must be live, slow, or fixed')
        a, single, p = self._inputs(key, x)
        target = np.asarray(y, dtype=np.float64)
        if not single or target.shape != (_OUTPUT,) or not np.isfinite(target).all():
            raise ValueError('learn expects one finite input and a finite 32-vector target')
        if p is None:
            p = self._new(key, a.shape[1])
            self._experts[key] = p
        z = np.clip(a[0], -5.0, 5.0) / np.sqrt(a.shape[1])
        h = np.tanh(z @ p['w'] + p['b'])
        pred = np.tanh(h @ p['v'] + p['c'])
        delta = np.clip(pred - target, -2.0, 2.0) * (1.0 - pred * pred)
        hidden_delta = (p['v'] @ delta) * (1.0 - h * h)
        hidden_delta = np.clip(hidden_delta, -2.0, 2.0)
        p['w'] -= 0.03 * np.outer(z, hidden_delta)
        p['b'] -= 0.03 * hidden_delta
        if mode != 'fixed':
            rate = 0.08 if mode == 'live' else 0.008
            p['v'] -= (rate / _HIDDEN) * np.outer(h, delta)
            p['c'] -= rate * delta

    def refit(self, key, X, Y, Q, ridge=1e-2):
        """Fit an independent ridge reader on frozen features and predict Q.

        The intercept is regularized as well. With no training rows, return
        zero predictions. Neither this method nor the reader modifies the expert.
        """
        x, _, _ = self._inputs(key, X)
        q, single, _ = self._inputs(key, Q)
        if x.shape[1] != q.shape[1]:
            raise ValueError('training and query dimensions differ')
        y = np.asarray(Y, dtype=np.float64)
        if y.shape != (len(x), _OUTPUT) or not np.isfinite(y).all():
            raise ValueError('Y must be a finite matrix with 32 columns')
        if not np.isfinite(ridge) or ridge <= 0:
            raise ValueError('ridge must be positive and finite')
        if len(x) == 0:
            out = np.zeros((len(q), _OUTPUT))
        else:
            h = np.column_stack((self.features(key, x), np.ones(len(x))))
            hq = np.column_stack((self.features(key, q), np.ones(len(q))))
            # The dual system avoids solving a 65-by-65 system for small samples.
            if len(x) < h.shape[1]:
                weights = h.T @ np.linalg.solve(h @ h.T + ridge * np.eye(len(x)), y)
            else:
                weights = np.linalg.solve(h.T @ h + ridge * np.eye(h.shape[1]), h.T @ y)
            out = hq @ weights
        return out[0] if single else out

    def save(self):
        """Return a detached, JSON-compatible snapshot."""
        return {'seed': self.seed, 'experts': {
            key: {name: value.tolist() for name, value in p.items()}
            for key, p in self._experts.items()}}

    @classmethod
    def load(cls, state):
        obj = cls(state['seed'])
        obj._experts = {key: {name: np.asarray(value, dtype=np.float64).copy()
                              for name, value in p.items()}
                        for key, p in state['experts'].items()}
        return obj
