"""A train-calibrated, causal compute gate for motion forecasts.

The caller computes persistence for every window and invokes its expensive
forecast only where ``choose`` returns true.  ``fit`` must receive training
examples exclusively; evaluation targets and deep forecasts never enter score.
"""
import json
import numpy as np


class Gate:
    def __init__(self, seed=0):
        self.seed = int(seed)
        self._fitted = False

    @staticmethod
    def _inputs(desc, cheap):
        desc, cheap = np.asarray(desc, dtype=float), np.asarray(cheap, dtype=float)
        if desc.ndim != 2 or cheap.ndim != 2 or cheap.shape[1] != 32 or len(desc) != len(cheap):
            raise ValueError('expected desc [N,D] and cheap [N,32]')
        if not np.isfinite(desc).all() or not np.isfinite(cheap).all():
            raise ValueError('inputs must be finite')
        return np.concatenate((desc, cheap), axis=1)

    def _features(self, x):
        z = np.clip((x - self.mean) / self.scale, -8, 8)
        return np.column_stack((np.ones(len(z)), z, np.tanh(z @ self.projection + self.bias)))

    def fit(self, desc, cheap, deep, y):
        x = self._inputs(desc, cheap)
        deep, y = np.asarray(deep, dtype=float), np.asarray(y, dtype=float)
        if len(x) < 2 or deep.shape != (len(x), 32) or y.shape != deep.shape:
            raise ValueError('expected at least two training examples and deep, y [N,32]')
        if not np.isfinite(deep).all() or not np.isfinite(y).all():
            raise ValueError('training targets must be finite')
        # Positive values mean the deep forecast reduces mean squared error.
        benefit = np.mean((x[:, -32:] - y) ** 2 - (deep - y) ** 2, axis=1)
        self.mean = x.mean(axis=0)
        self.scale = x.std(axis=0)
        self.scale[self.scale < 1e-8] = 1.0
        rng = np.random.default_rng(self.seed)
        n_features = min(128, max(32, len(x) // 4))
        self.projection = rng.normal(0, 1 / np.sqrt(x.shape[1]), (x.shape[1], n_features))
        self.bias = rng.uniform(-1, 1, n_features)
        features = self._features(x)
        penalty = np.eye(features.shape[1]) * max(1.0, len(x) * 0.01)
        penalty[0, 0] = 0
        self.coef = np.linalg.solve(features.T @ features + penalty, features.T @ benefit)
        predicted = features @ self.coef
        self.calibration = np.quantile(predicted, np.linspace(0, 1, 101))
        self._fitted = True
        return self

    def score(self, desc, cheap):
        if not self._fitted:
            raise ValueError('fit or load the gate first')
        x = self._inputs(desc, cheap)
        if x.shape[1] != len(self.mean):
            raise ValueError('descriptor width differs from training')
        return self._features(x) @ self.coef

    def choose(self, scores, fraction=0.25):
        """Select floor(fraction * group length) per group, online.

        The final group's length is known in advance. Decisions use the current
        score, a fixed training-calibrated threshold, and the remaining quota;
        they do not depend on other groups or later scores.
        """
        if not self._fitted:
            raise ValueError('fit or load the gate first')
        scores = np.asarray(scores, dtype=float)
        if scores.ndim != 1 or not np.isfinite(scores).all():
            raise ValueError('scores must be a finite vector')
        if not np.isfinite(fraction) or not 0 <= fraction <= 1:
            raise ValueError('fraction must be between zero and one')
        threshold = np.interp(1 - fraction, np.linspace(0, 1, 101), self.calibration)
        selected = np.zeros(len(scores), dtype=bool)
        for start in range(0, len(scores), 16):
            length = min(16, len(scores) - start)
            remaining = int(np.floor(fraction * length))
            for i in range(length):
                slots = length - i
                if remaining and (remaining == slots or scores[start + i] >= threshold):
                    selected[start + i] = True
                    remaining -= 1
        return selected

    def save(self):
        if not self._fitted:
            raise ValueError('fit or load the gate first')
        return json.dumps({'version': 1, 'seed': self.seed, **{name: getattr(self, name).tolist() for name in ('mean', 'scale', 'projection', 'bias', 'coef', 'calibration')}}, allow_nan=False)

    @classmethod
    def load(cls, payload):
        data = json.loads(payload) if isinstance(payload, (str, bytes, bytearray)) else payload
        if data['version'] != 1:
            raise ValueError('unsupported gate version')
        gate = cls(data['seed'])
        for name in ('mean', 'scale', 'projection', 'bias', 'coef', 'calibration'):
            setattr(gate, name, np.asarray(data[name], dtype=float))
        gate._fitted = True
        return gate
