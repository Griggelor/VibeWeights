"""PT11L. Fit one immutable ranking rule from a head's completed checks.

The host retains versions and decides which rounds have matured. Replaying a
prefix with a withdrawn check never updates a rule saved at an earlier date.
"""
from math import fsum, isfinite, sqrt

from .school10 import require
from .sprout11h import _finite


def _bounded(x):
    return type(x) in (float, int) and 0 <= x <= 1


def _vector(x, dimension):
    require(type(x) is tuple and len(x) == dimension and all(map(_bounded, x)),
            "expected one bounded feature vector")


def score(weights, vector):
    """Return the unrestricted predicted ranking score. Smaller is better."""
    require(type(weights) is tuple and weights and all(map(_finite, weights)),
            "invalid private ranking rule")
    _vector(vector, len(weights))
    try:
        value = fsum(a*b for a, b in zip(weights, vector, strict=True))
    except OverflowError as exc:
        raise ValueError("ranking score overflow") from exc
    require(isfinite(value), "invalid ranking score")
    return value


def _center(column):
    mean = fsum(column)/len(column)
    return [x-mean for x in column]


def _observations(history, dimension):
    for row in history:
        require(type(row) in (tuple, list) and len(row) == 2, "invalid round")
        features, outcomes = row
        require(type(features) is dict and type(outcomes) is dict, "missing round data")
        for name, vector in features.items():
            require(type(name) is str and name.strip(), "invalid candidate")
            _vector(vector, dimension)
        if not outcomes:
            continue
        require(features.keys() == outcomes.keys() and all(map(_bounded, outcomes.values())),
                "expected one completed check per candidate")
        if len(features) < 2:
            continue
        # Sum over unordered pairs via m times the centered cross product.
        # Keep each round separate so unrelated candidates never form a pair.
        residuals = [outcomes[k]-v[0] for k, v in features.items()]
        columns = [_center(c) for c in zip(*features.values(), strict=True)]
        yield len(features), columns, _center(residuals)


def fit(history, dimension):
    """Fit all within-round Brier differences with unit ridge toward (1,0,...).

    A history row maps candidate names to feature tuples and to later Brier
    errors. An empty error dictionary supplies no evidence. Solve for the
    correction to the first feature, keeping a perfect prior exactly intact.
    """
    require(type(history) is list, "expected private history")
    require(type(dimension) is int and dimension > 0, "invalid feature dimension")
    data = list(_observations(history, dimension))
    if not data:
        return (1.,)+(0.,)*(dimension-1)

    # Cholesky of I + X'X and forward substitution for X' residual.
    lower, forward = [], []
    for i in range(dimension):
        row = []
        for j in range(i+1):
            entry = fsum(m*a*b for m, x, _ in data for a, b in zip(x[i], x[j], strict=True))
            if j < i:
                used = fsum(a*b for a, b in zip(row, lower[j][:-1], strict=True))
                row.append((entry-used)/lower[j][j])
            else:
                diagonal = 1.+(entry-fsum(a*a for a in row))
                require(diagonal > 0, "unstable ranking rule")
                row.append(sqrt(diagonal))
        target = fsum(m*a*b for m, x, y in data for a, b in zip(x[i], y, strict=True))
        solved = fsum(a*b for a, b in zip(row[:-1], forward, strict=True))
        forward.append((target-solved)/row[i])
        lower.append(row)

    weights = [0.]*dimension
    for i in reversed(range(dimension)):
        solved = fsum(lower[j][i]*weights[j] for j in range(i+1, dimension))
        weights[i] = (forward[i]-solved)/lower[i][i]
    weights[0] += 1.
    require(all(map(isfinite, weights)), "nonfinite ranking rule")
    return tuple(weights)
