"""PT11L. Private error calibration and questions chosen before seeing answers.

The host supplies a single head's completed checks in chronological order.
Missing advice adds no evidence. An empty round still ages the earlier checks.
"""
from math import fsum, isfinite
from sys import float_info

from .school10 import require


def _name(value):
    require(type(value) is str and value.strip(), "expected nonempty name")
    value.encode("utf-8")


def _unit(value):
    return type(value) in (float, int) and 0 <= value <= 1


def _context(values):
    require(type(values) is tuple and values and all(map(_unit, values)), "invalid context")


def estimate(context, history, *, local=True):
    """Estimate observed minus predicted Brier loss for each known adviser.

    Two neutral observations per adviser shrink sparse evidence toward zero.
    Add the returned correction to a current loss, using zero for a new name.
    """
    _context(context)
    require(type(local) is bool and type(history) is list, "invalid mode or history")
    samples = {}
    for age, row in enumerate(reversed(history)):
        require(type(row) in (tuple, list) and len(row) == 2, "invalid round")
        previous, errors = row
        _context(previous)
        require(len(context) == len(previous) and type(errors) is dict, "inconsistent round")
        weight = .95**age
        if local:
            weight /= 1 + 16*fsum((x-y)**2 for x, y in zip(context, previous, strict=True))
        for name, error in errors.items():
            _name(name)
            require(type(error) in (float, int) and -1 <= error <= 1, "invalid loss difference")
            terms, weights = samples.setdefault(name, ([], []))
            terms.append(weight*error)
            weights.append(weight)
    return {name: fsum(terms)/(2+fsum(weights)) for name, (terms, weights) in samples.items()}


def query(predictions, count):
    """Rank unlabeled points by disagreement across all candidates, ties by index."""
    require(type(predictions) is dict and predictions, "missing candidates")
    for name, values in predictions.items():
        _name(name)
        require(type(values) is list and all(map(_unit, values)), "invalid predictions")
    size = len(next(iter(predictions.values())))
    require(type(count) is int and 0 <= count <= size, "invalid question count")
    require(all(len(row) == size for row in predictions.values()), "inconsistent pool")

    def variance(i):
        mean = fsum(row[i] for row in predictions.values())/len(predictions)
        return fsum((row[i]-mean)**2 for row in predictions.values())/len(predictions)

    return sorted(range(size), key=lambda i: -round(variance(i), 12))[:count]


def influence(context, history, *, penalty=.01):
    """Fit the effect of stored, pre-choice corrections on later error contrasts.

    Each time slot holds its original context and zero or more (predicted,
    realized) contrasts against the same reference. A gap still ages evidence.
    """
    _context(context)
    require(type(history) is list and type(penalty) in (float, int)
            and 0 < penalty <= float_info.max, "invalid calibration")
    cross, squared = [], []
    for age, row in enumerate(reversed(history)):
        require(type(row) in (tuple, list) and len(row) == 2, "invalid time slot")
        prior, pairs = row
        _context(prior)
        require(len(context) == len(prior) and type(pairs) is list, "inconsistent calibration")
        w = .95**age/(1+16*fsum((x-y)**2 for x, y in zip(context, prior, strict=True)))
        for pair in pairs:
            require(type(pair) in (tuple, list) and len(pair) == 2, "invalid pair")
            c, d = pair
            require(all(type(v) in (int, float) and -2 <= v <= 2 for v in (c, d)), "invalid contrast")
            cross.append(w*c*d)
            squared.append(w*c*c)
    result = fsum(cross)/(penalty+fsum(squared))
    require(isfinite(result), "nonfinite influence")
    return result
