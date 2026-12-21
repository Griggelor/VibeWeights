"""PT11I. Rank a head's candidates using its own completed checks.

The caller keeps separate histories per head, oldest first. Append the current
round only after selection and independent evaluation. No teacher, model,
answers or shared state enter the selector.
"""
from math import fsum
from sys import float_info

from .school10 import require


def _candidate(name):
    require(type(name) is str and name.strip(), "expected a nonempty candidate ID")


def _loss(value):
    require(type(value) in (float, int) and 0 <= value <= 1, "invalid Brier loss")


def scores(losses, history, strength=1.):
    """Correct today's losses by the observed held-out minus selection gap.

    Four units of prior weight at zero damp sparse estimates. Each elapsed
    round ages evidence, including rounds where a candidate was absent.
    Scores are ranking quantities and can lie outside the Brier interval.
    """
    require(type(losses) is dict and losses, "expected current candidate losses")
    require(type(history) is list, "expected a list of completed rounds")
    require(type(strength) in (float, int) and 0 <= strength <= float_info.max,
            "expected finite nonnegative strength")
    for name, loss in losses.items():
        _candidate(name)
        _loss(loss)

    gaps = {}
    for age, completed in enumerate(reversed(history)):
        require(type(completed) is dict, "expected a mapping of completed checks")
        weight = .8**age
        for name, pair in completed.items():
            _candidate(name)
            require(type(pair) in (tuple, list) and len(pair) == 2,
                    "expected selection and held-out losses")
            selection, heldout = pair
            _loss(selection)
            _loss(heldout)
            if name in losses:
                errors, weights = gaps.setdefault(name, ([], []))
                errors.append(weight * (heldout - selection))
                weights.append(weight)

    result = dict(losses)
    for name, (errors, weights) in gaps.items():
        correction = fsum(errors) / (4 + fsum(weights))
        result[name] += strength * correction
    return result


def select(losses, history, strength=1.):
    """Break ties at twelve decimal places by current proposal order."""
    values = scores(losses, history, strength)
    return min(values, key=lambda name: round(values[name], 12))
