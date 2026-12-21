"""PT11H. Question a surprising answer using only this head's prior forecasts.

The host authorizes the second source and charges the request. Surprise alone
cannot justify changing a label. Keep the original replies for replay.
"""
from math import fsum

from .school10 import require


def _reply(y):
    return y is None or (type(y) is int and y in (0, 1))


def _answers(answers):
    require(type(answers) in (list, tuple) and all(map(_reply, answers)),
            "expected binary or missing replies")


def _validate(predictions, answers):
    _answers(answers)
    require(type(predictions) in (list, tuple) and len(predictions) == len(answers)
            and all(type(p) in (float, int) and 0 <= p <= 1 for p in predictions),
            "expected one probability per request")


def select(predictions, answers):
    """Return the earliest largest rounded discrepancy, or None without replies."""
    _validate(predictions, answers)
    eligible = (i for i, y in enumerate(answers) if y is not None)
    return max(eligible, key=lambda i: round(abs(predictions[i] - answers[i]), 12),
               default=None)


def resolve(answers, index, second):
    """Apply one authorized recheck. A missing recheck retires the disputed reply."""
    _answers(answers)
    require(type(index) is int and 0 <= index < len(answers) and answers[index] is not None,
            "expected an answered request")
    require(_reply(second), "invalid second reply")
    revised = list(answers)
    revised[index] = second
    return revised


def assess(predictions, answers):
    """Return the mean Brier loss over available replies, with no imputation."""
    _validate(predictions, answers)
    count = len(answers) - answers.count(None)
    if not count:
        return None
    return fsum((p - y)**2 for p, y in zip(predictions, answers, strict=True)
                if y is not None) / count
