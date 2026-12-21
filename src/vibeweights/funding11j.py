"""PT11J. Pick one affordable action or use a free slot.

One head supplies its own oldest-first feedback and present Brier loss.
The host owns the ordered quotas and accounts for the returned action.
None denotes an explicit free slot with no measured marginal gain.
"""
from math import fsum, sqrt

from .school10 import require


def _surprise(value):
    require(type(value) in (float, int) and 0 <= value <= 1, "invalid surprise")


def _action(key):
    require(key is None or (type(key) is str and key.strip()), "invalid action")


def _validate(surprise, history, remaining):
    _surprise(surprise)
    require(type(remaining) is dict and None in remaining, "missing free quota")
    for action, count in remaining.items():
        _action(action)
        require(type(count) is int and count >= 0, "invalid quota")
    require(any(remaining.values()), "no slots remaining")
    require(type(history) is list, "expected completed rounds")
    for row in history:
        require(type(row) in (tuple, list) and len(row) == 4, "expected a funding record")
        previous, action, first, later = row
        _surprise(previous)
        _action(action)
        for gain in (first, later):
            require(gain is None or (action is not None and type(gain) in (int, float)
                                     and -1 <= gain <= 1), "invalid marginal gain")


def _rank(terms, explore):
    total = fsum(w for w, _ in terms)
    estimate = fsum(w*gain for w, gain in terms)/(2 + total)
    bonus = .01/sqrt(1 + total) if explore or not terms else 0.
    return round(estimate + bonus, 12)


def choose(surprise, history, remaining):
    """Use every funded quota exactly when repeated to exhaustion by the host."""
    _validate(surprise, history, remaining)
    available = [action for action, count in remaining.items() if count]
    if len(available) == 1:
        return available[0]

    free = remaining[None]
    if free:
        # Even withdrawn gains and former actions contribute to the surprise distribution.
        observed = sorted([row[0] for row in history] + [surprise])
        index = free*len(observed)//sum(remaining.values())
        if surprise < observed[index]:
            return None

    actions = [key for key in available if key is not None]
    return _best(surprise, history, actions, bool(free), True)


def optional(surprise, history, actions, *, explore=True):
    """The host permits an action but need not spend any additional resources."""
    require(type(actions) is tuple and None not in actions and actions
            and all(type(k) is str for k in actions) and len(set(actions)) == len(actions)
            and type(explore) is bool, "invalid options")
    _validate(surprise, history, {**dict.fromkeys(actions, 1), None: 1})
    return _best(surprise, history, actions, True, explore)


def _best(surprise, history, actions, free, explore):
    terms = {action: [] for action in actions}
    for age, (previous, action, first, later) in enumerate(reversed(history)):
        if action in terms:
            gains = [v for v in (first, later) if v is not None]
            if gains:
                weight = .9**age/(1 + 16*(previous-surprise)**2)
                terms[action].append((weight, fsum(gains)/len(gains)))
    ranks = {action: _rank(samples, explore) for action, samples in terms.items()}
    best = max(ranks, key=ranks.__getitem__)
    return None if free and ranks[best] <= 0 else best
