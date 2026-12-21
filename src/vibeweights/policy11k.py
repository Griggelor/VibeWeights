"""PT11K. A head funds a test length and exploration bonus before judging its options.

Each completed round contributes a surprise and its independent Brier checks.
An empty check map keeps the time slot after withdrawal. The caller separates
heads, retains the actual choice counts and controls which plans are affordable.
"""
from math import fsum, isfinite, sqrt
from sys import float_info

from .school10 import require


def _unit(value):
    require(type(value) in (float, int) and 0 <= value <= 1, "invalid surprise or Brier loss")


def _size(value):
    require(type(value) is int and value > 0, "expected positive sample count")


def _rate(value):
    require(type(value) in (float, int) and 0 <= value <= float_info.max,
            "expected finite nonnegative price or bonus")


def _menu(values, validate):
    require(type(values) is tuple and values, "expected funded options")
    for value in values:
        validate(value)
    require(all(a < b for a, b in zip(values, values[1:])), "expected increasing options")
    return set(values)


def plan(sizes, bonuses, history, surprise, *, price=.001):
    """Minimize estimated loss plus sample cost. Prefer smaller tests, then bonuses."""
    allowed_sizes = _menu(sizes, _size)
    allowed_bonuses = _menu(bonuses, _rate)
    _rate(price)
    _unit(surprise)
    require(type(history) is list, "expected completed rounds")
    samples = {}
    for age, row in enumerate(reversed(history)):
        require(type(row) in (list, tuple) and len(row) == 2, "invalid completed round")
        previous, checks = row
        _unit(previous)
        require(type(checks) is dict, "expected independent checks")
        weight = .9**age/(1 + 16*(previous-surprise)**2)
        for key, loss in checks.items():
            require(type(key) is tuple and len(key) == 2, "invalid plan")
            size, bonus = key
            _size(size)
            _rate(bonus)
            _unit(loss)
            if size in allowed_sizes and bonus in allowed_bonuses:
                errors, weights = samples.setdefault(key, ([], []))
                errors.append(weight*loss)
                weights.append(weight)

    def estimate(key):
        errors, weights = samples.get(key, ((), ()))
        prior = (.5 + fsum(errors))/(2 + fsum(weights))
        try:
            score = prior + price*key[0] if price else prior
        except OverflowError as exc:
            raise ValueError("unrepresentable test cost") from exc
        require(isfinite(score), "unrepresentable test cost")
        return round(score, 12)

    return min(((size, bonus) for size in sizes for bonus in bonuses), key=estimate)


def _name(value):
    require(type(value) is str and value.strip(), "expected nonempty candidate name")


def rank(losses, counts, bonus):
    """Choose one candidate, discounting scores by actual previous use only."""
    require(type(losses) is dict and losses and type(counts) is dict, "invalid candidates or counts")
    _rate(bonus)
    for name, count in counts.items():
        _name(name)
        require(type(count) is int and count >= 0, "invalid choice count")

    def adjusted(name):
        _name(name)
        loss = losses[name]
        require(type(loss) in (int, float) and abs(loss) <= float_info.max, "invalid score")
        try:
            score = loss - bonus/sqrt(1 + counts.get(name, 0))
        except OverflowError as exc:
            raise ValueError("unrepresentable choice count") from exc
        require(isfinite(score), "unrepresentable adjusted score")
        return round(score, 12)

    return min(losses, key=adjusted)
