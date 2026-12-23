"""Causal selection between forecasts using only visible descriptors and guesses.

Training targets are per-expert mean squared errors; inference never uses outcomes.
"""

import numpy as np


def _costs(costs):
    a = np.asarray(costs, dtype=float)
    if a.ndim != 1 or a.size == 0 or not np.all(np.isfinite(a)) or np.any(a < 0):
        raise ValueError("costs must be a nonempty vector of finite nonnegative values")
    return a.copy()


def _x(x, d=None, allow_empty=True):
    a = np.asarray(x, dtype=float)
    if a.ndim != 2 or a.shape[1] == 0 or (d is not None and a.shape[1] != d):
        raise ValueError("x must have shape (N, D), with the fitted D")
    if (not allow_empty and not len(a)) or not np.all(np.isfinite(a)):
        raise ValueError("x must contain finite values and training must be nonempty")
    return a


def _guesses(guesses, n, k):
    a = np.asarray(guesses, dtype=float)
    if a.shape != (n, k, 32) or not np.all(np.isfinite(a)):
        raise ValueError("guesses must be finite with shape (N, K, 32)")
    return a


def _outcomes(y, n):
    a = np.asarray(y, dtype=float)
    if a.shape != (n, 32) or not np.all(np.isfinite(a)):
        raise ValueError("y must be finite with shape (N, 32)")
    return a


def _features(x, guesses):
    # Per expert, distances to all forecasts are available at prediction time.
    delta = guesses[:, :, None, :] - guesses[:, None, :, :]
    distances = np.mean(delta * delta, axis=-1)
    return np.concatenate((np.broadcast_to(x[:, None, :],
                                           (len(x), guesses.shape[1], x.shape[1])),
                           distances), axis=2)


class Selector:
    """Ridge estimates of each expert's conditional squared error.

    ``costs`` are additive penalties in the same units as mean squared error.
    Ties are resolved by choosing the lowest expert index.
    """

    def __init__(self, costs, ridge=1.0):
        self.costs = _costs(costs)
        self.ridge = float(ridge)
        if not np.isfinite(self.ridge) or self.ridge < 0:
            raise ValueError("ridge must be finite and nonnegative")
        self._fitted = False

    def fit(self, x, guesses, y):
        x = _x(x, allow_empty=False)
        guesses = _guesses(guesses, len(x), len(self.costs))
        y = _outcomes(y, len(x))
        features = _features(x, guesses)
        errors = np.mean((guesses - y[:, None, :]) ** 2, axis=2)
        if not np.all(np.isfinite(features)) or not np.all(np.isfinite(errors)):
            raise ValueError("inputs are too large to compute finite errors")
        mean = features.mean(axis=0)
        scale = features.std(axis=0)
        scale[scale < 1e-12] = 1.0
        z = (features - mean) / scale
        coefficients = np.empty((len(self.costs), z.shape[2] + 1))
        for k in range(len(self.costs)):
            design = np.column_stack((np.ones(len(x)), z[:, k, :]))
            # Augmentation gives a stable least-squares solution even at ridge=0.
            penalty = np.eye(design.shape[1]) * np.sqrt(self.ridge)
            penalty[0, 0] = 0
            coefficients[k] = np.linalg.lstsq(
                np.vstack((design, penalty)),
                np.concatenate((errors[:, k], np.zeros(design.shape[1]))), rcond=None)[0]
        self.mean_, self.scale_, self.coefficients_ = mean, scale, coefficients
        self.n_features_in_ = x.shape[1]
        self._fitted = True
        return self

    def estimate(self, x, guesses):
        """Return nonnegative estimated MSE, excluding inference costs."""
        if not self._fitted:
            raise ValueError("selector must be fitted first")
        x = _x(x, self.n_features_in_)
        guesses = _guesses(guesses, len(x), len(self.costs))
        features = _features(x, guesses)
        if not np.all(np.isfinite(features)):
            raise ValueError("inputs are too large to compute finite disagreement")
        z = (features - self.mean_) / self.scale_
        return np.maximum(0.0, self.coefficients_[:, 0] +
                          np.einsum('nkp,kp->nk', z, self.coefficients_[:, 1:]))

    def choose(self, x, guesses):
        return np.argmin(self.estimate(x, guesses) + self.costs, axis=1)

    def save(self, path):
        if not self._fitted:
            raise ValueError("selector must be fitted first")
        with open(path, 'wb') as f:
            np.savez(f, costs=self.costs, ridge=self.ridge, mean=self.mean_,
                     scale=self.scale_, coefficients=self.coefficients_,
                     n_features=self.n_features_in_)

    @classmethod
    def load(cls, path):
        with np.load(path, allow_pickle=False) as data:
            obj = cls(data['costs'], float(data['ridge']))
            obj.mean_ = np.array(data['mean'], dtype=float)
            obj.scale_ = np.array(data['scale'], dtype=float)
            obj.coefficients_ = np.array(data['coefficients'], dtype=float)
            obj.n_features_in_ = int(data['n_features'])
        k, d = len(obj.costs), obj.n_features_in_
        if (d < 1 or obj.mean_.shape != (k, d + k) or
            obj.scale_.shape != obj.mean_.shape or
            obj.coefficients_.shape != (k, d + k + 1) or
            not np.all(np.isfinite(obj.mean_)) or
            not np.all(np.isfinite(obj.scale_)) or np.any(obj.scale_ <= 0) or
            not np.all(np.isfinite(obj.coefficients_))):
            raise ValueError("invalid saved selector")
        obj._fitted = True
        return obj


def simple(train_x, train_guesses, y, costs, test_x):
    """Fit one threshold on the first visible descriptor and select per region."""
    costs = _costs(costs)
    x = _x(train_x, allow_empty=False)
    guesses = _guesses(train_guesses, len(x), len(costs))
    y = _outcomes(y, len(x))
    test = _x(test_x, x.shape[1])
    errors = np.mean((guesses - y[:, None, :]) ** 2, axis=2) + costs
    if not np.all(np.isfinite(errors)):
        raise ValueError("inputs are too large to compute finite errors")
    order = np.argsort(x[:, 0], kind='stable')
    values, errors = x[order, 0], errors[order]
    cumulative = np.cumsum(errors, axis=0)
    total = cumulative[-1]
    best_loss = np.min(total)
    left_expert = right_expert = int(np.argmin(total))
    threshold = None
    for i in range(1, len(x)):
        if values[i - 1] == values[i]:
            continue
        left, right = cumulative[i - 1], total - cumulative[i - 1]
        loss = np.min(left) + np.min(right)
        if loss < best_loss:
            best_loss = loss
            threshold = values[i - 1]
            left_expert, right_expert = int(np.argmin(left)), int(np.argmin(right))
    if threshold is None:
        return np.full(len(test), left_expert, dtype=int)
    return np.where(test[:, 0] <= threshold, left_expert, right_expert)
