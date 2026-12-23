"""Learn when another unroll step is worth its compute cost.

Fit on teacher-side development examples only. Targets are realized squared-error
reductions from continuing and then following the fitted later policy, less the
cost of the steps actually taken. This is fitted policy evaluation on the same
examples, not an unbiased evaluation; assess the resulting policy on held-out
cases. Ridge regression and observable prefix summaries limit what it can learn,
and a budget must have been represented by the training unroll.
"""
import numpy as np


def _paths(paths):
    a = np.asarray(paths, dtype=float)
    if a.ndim != 3 or a.shape[2] != 32 or a.shape[1] < 1:
        raise ValueError('paths must have shape (N, K, 32), K >= 1')
    return a


def _features(prefix):
    last = prefix[:, -1, :]
    mean = last.mean(axis=1)
    rms = np.sqrt(np.mean(last * last, axis=1))
    std = last.std(axis=1)
    if prefix.shape[1] > 1:
        change = last - prefix[:, -2, :]
        delta = np.sqrt(np.mean(change * change, axis=1))
        signed = change.mean(axis=1)
    else:
        delta = np.zeros(len(last))
        signed = delta
    return np.column_stack((mean, rms, std, delta, signed,
                            mean * mean, rms * rms, std * std,
                            delta * delta, signed * signed))


def _regress(x, y):
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale < 1e-10] = 1.0
    z = (x - center) / scale
    # An unpenalized intercept and modest regularization make constant features safe.
    coef = np.linalg.solve(z.T @ z + 0.001 * np.eye(z.shape[1]), z.T @ (y - y.mean()))
    return {'center': center.tolist(), 'scale': scale.tolist(),
            'coef': coef.tolist(), 'intercept': float(y.mean())}


def _predict(model, x):
    return ((x - np.asarray(model['center'])) / np.asarray(model['scale'])) @ np.asarray(model['coef']) + model['intercept']


class Depth:
    """Stopping policy for a fixed per-step cost in mean squared error units."""

    def __init__(self, cost=0.005):
        self.cost = float(cost)
        if not np.isfinite(self.cost) or self.cost < 0:
            raise ValueError('cost must be finite and nonnegative')
        self._models = None

    def fit(self, paths, truth):
        p = _paths(paths)
        y = np.asarray(truth, dtype=float)
        if len(p) == 0 or y.shape != (len(p), 32):
            raise ValueError('truth must have shape (N, 32) with N > 0')
        if not np.isfinite(p).all() or not np.isfinite(y).all():
            raise ValueError('training data must be finite')
        loss = np.mean((p - y[:, None, :]) ** 2, axis=2)
        if not np.isfinite(loss).all():
            raise ValueError('training losses must be finite')
        features = [_features(p[:, :i, :]) for i in range(1, p.shape[1])]
        models = [[]]
        # Fit each possible horizon so a shorter budget has the correct terminal value.
        for budget in range(2, p.shape[1] + 1):
            horizon = [None] * (budget - 1)
            realized = loss[:, budget - 1].copy()
            for i in range(budget - 1, 0, -1):
                advantage = loss[:, i - 1] - (self.cost + realized)
                model = _regress(features[i - 1], advantage)
                horizon[i - 1] = model
                # Realized loss-plus-cost under the learned continuation policy.
                realized = np.where(_predict(model, features[i - 1]) > 0,
                                    self.cost + realized, loss[:, i - 1])
            models.append(horizon)
        self._models = models
        return self

    def more(self, prefix, budget):
        if self._models is None:
            raise ValueError('fit or load the controller first')
        p = _paths(prefix)
        if isinstance(budget, (bool, np.bool_)) or not isinstance(budget, (int, np.integer)):
            raise ValueError('budget must be an integer')
        if budget < 1 or budget > len(self._models) or p.shape[1] > budget:
            raise ValueError('budget must cover the prefix and be within the trained horizon')
        if not np.isfinite(p).all():
            raise ValueError('observed prefix must be finite')
        if p.shape[1] == budget:
            return np.zeros(len(p), dtype=bool)
        return _predict(self._models[budget - 1][p.shape[1] - 1], _features(p)) > 0

    def choose(self, paths):
        p = _paths(paths)
        if self._models is None or p.shape[1] > len(self._models):
            raise ValueError('fit a controller for this budget first')
        n, budget, _ = p.shape
        result = np.ones(n, dtype=int)
        active = np.ones(n, dtype=bool)
        for i in range(1, budget):
            indexes = np.flatnonzero(active)
            if not len(indexes):
                break
            continuing = self.more(p[indexes, :i, :], budget)
            active[indexes[~continuing]] = False
            result[indexes[continuing]] = i + 1
        # Validate the final state only for cases which reached it.
        if np.any(active) and not np.isfinite(p[active, budget - 1, :]).all():
            raise ValueError('observed prefix must be finite')
        return result

    def save(self):
        if self._models is None:
            raise ValueError('fit or load the controller first')
        import copy
        return {'version': 1, 'cost': self.cost, 'models': copy.deepcopy(self._models)}

    @classmethod
    def load(cls, data):
        import copy
        if not isinstance(data, dict) or data.get('version') != 1:
            raise ValueError('invalid controller state')
        obj = cls(data.get('cost'))
        models = data.get('models')
        if not isinstance(models, list) or not models or models[0] != []:
            raise ValueError('invalid controller models')
        try:
            for b, horizon in enumerate(models, 1):
                if not isinstance(horizon, list) or len(horizon) != b - 1:
                    raise ValueError('invalid controller horizon')
                for model in horizon:
                    for key in ('center', 'scale', 'coef'):
                        v = np.asarray(model[key], dtype=float)
                        if v.shape != (10,) or not np.isfinite(v).all():
                            raise ValueError('invalid model coefficients')
                        if key == 'scale' and np.any(v <= 0):
                            raise ValueError('invalid model scale')
                    if not np.isfinite(float(model['intercept'])):
                        raise ValueError('invalid model intercept')
        except (KeyError, TypeError, OverflowError) as exc:
            raise ValueError('invalid controller state') from exc
        obj._models = copy.deepcopy(models)
        return obj
