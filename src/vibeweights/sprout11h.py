"""PT11H. Grow a private radial readout on top of supplied baseline logits.

The caller owns one immutable tuple of (center, width, weight) per learner.
No shared model or external teacher is visible here. Adding a center and
training its coefficient are separate, reversible decisions.
"""
from math import dist, exp, fsum, isfinite
from sys import float_info

from .school10 import require


def _finite(value):
    return type(value) in (float, int) and abs(value) <= float_info.max


def _point(x, dimension):
    require(type(x) is tuple and len(x) > 0 and
            (dimension is None or len(x) == dimension) and all(map(_finite, x)),
            "expected uniform finite coordinates")
    return len(x)


def _validate(units, rows, size):
    require(type(units) is tuple, "expected private unit tuple")
    dimension = None
    for unit in units:
        require(type(unit) is tuple and len(unit) == 3, "invalid radial unit")
        center, width, weight = unit
        dimension = _point(center, dimension)
        require(_finite(width) and width > 0 and _finite(weight), "invalid parameters")
    require(type(rows) in (list, tuple), "expected a row sequence")
    for row in rows:
        require(type(row) in (list, tuple) and len(row) == size and _finite(row[1]),
                "expected a point and a finite baseline logit")
        dimension = _point(row[0], dimension)
        if size == 3:
            require(type(row[2]) is int and row[2] in (0, 1), "expected a confirmed label")


def _basis(x, center, width):
    # Scaling the distance first avoids squaring near-zero widths.
    d = dist(x, center)
    if not isfinite(d):
        # A finite normalized distance may still exceed the range before division.
        d = dist(tuple(v/width for v in x), tuple(v/width for v in center))
        if not isfinite(d):
            return 0.
    else:
        d /= width
    return exp(-.5*d*d)


def _sigmoid(logit, residuals):
    try:
        z = logit + fsum(residuals)
    except OverflowError as exc:
        raise ValueError("residual sum overflow") from exc
    require(isfinite(z), "nonfinite adjusted logit")
    if z >= 0:
        return 1. / (1. + exp(-z))
    e = exp(z)
    return e / (1. + e)


def _predict(units, x, logit):
    return _sigmoid(logit, (w*_basis(x, c, r) for c, r, w in units if w))


def probability(units, x, logit):
    """Evaluate one local prediction without altering the input state."""
    _validate(units, ((x, logit),), 2)
    return _predict(units, x, logit)


def probabilities(units, rows):
    """Evaluate a batch of (x, logit) rows with one parameter validation."""
    _validate(units, rows, 2)
    return [_predict(units, x, logit) for x, logit in rows]


def grow(units, batch, width):
    """Place one neutral unit at the most surprising unseen center."""
    _validate(units, batch, 3)
    require(_finite(width) and width > 0, "invalid width")
    occupied = {c for c, _, _ in units}
    best, error = None, -1.
    for x, logit, y in batch:
        if x not in occupied:
            score = round(abs(y - _predict(units, x, logit)), 12)
            if score > error:
                best, error = x, score
    return units if best is None else units + ((best, float(width), 0.),)


def fit(units, batch, rate=.5):
    """One ordered online pass, updating all coefficients together per row."""
    _validate(units, batch, 3)
    require(_finite(rate) and rate >= 0, "invalid learning rate")
    if not units or not batch or not rate:
        return units
    weights = [w for _, _, w in units]
    for x, logit, y in batch:
        a = [_basis(x, c, r) for c, r, _ in units]
        p = _sigmoid(logit, (w*v for w, v in zip(weights, a, strict=True)))
        norm = max(1., fsum(v*v for v in a))
        weights = [w + rate*(y-p)*v/norm for w, v in zip(weights, a, strict=True)]
        require(all(map(isfinite, weights)), "nonfinite local coefficient")
    return tuple((c, r, w) for (c, r, _), w in zip(units, weights, strict=True))
