"""PT11K. One private, growing correction to a candidate's Brier score.

Rank the current alternatives before calling observe with any new outcomes.
Only the caller knows which checks are complete. To withdraw one, replay the
remaining observations in order from a fresh instance.
"""
from math import dist, exp, fsum, isfinite

from .school10 import require
from .sprout11h import _finite


def _bounded(x):
    return type(x) in (float, int) and 0 <= x <= 1


def _activation(center, features, width):
    d = dist(center, features)/width
    # Beyond 40 the Gaussian rounds to zero. Squaring d might overflow.
    return exp(-.5 * d**2) if d < 40 else 0.


class Criterion:
    """Learn a residual from completed independent checks in this head alone."""

    def __init__(self, width=.35, rate=.5):
        require(_finite(width) and width > 0, "invalid radial width")
        require(_finite(rate) and rate >= 0, "invalid learning rate")
        self._width = float(width)
        self._rate = float(rate)
        self._dimension = None
        self._units = ()

    @property
    def units(self):
        """Immutable snapshot of (center, weight) pairs in observation order."""
        return self._units

    def _evaluate(self, features):
        require(type(features) is tuple and features and all(map(_bounded, features))
                and self._dimension in (None, len(features)), "invalid feature vector")
        activations = [_activation(c, features, self._width) for c, _ in self._units]
        try:
            score = features[0] + fsum(w*a for (_, w), a in
                                       zip(self._units, activations, strict=True))
        except OverflowError as exc:
            raise ValueError("criterion overflow") from exc
        require(isfinite(score), "nonfinite criterion")
        return score, activations

    def predict(self, features):
        """Rank on the unbounded corrected score without changing the model."""
        return self._evaluate(features)[0]

    def observe(self, features, observed):
        """Use one later Brier error to update all weights simultaneously."""
        require(_bounded(observed), "invalid check")
        score, activations = self._evaluate(features)
        error = observed - score
        units = self._units
        if round(error, 12) and all(c != features for c, _ in units):
            units += ((features, 0.),)
            activations.append(1.)
        if error and units:
            scale = max(1., fsum(a**2 for a in activations))
            units = tuple((c, w + self._rate*error*a/scale)
                          for (c, w), a in zip(units, activations, strict=True))
            require(all(isfinite(w) for _, w in units), "nonfinite criterion update")
        self._dimension = len(features)
        self._units = units
