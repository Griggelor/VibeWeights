"""PT11J. Allocate a verification budget using one head's previous rounds.

The host passes oldest-first histories with only the feedback available at
decision time. Missing values retain their time slot. Previously unavailable
names and widths may enter, leave and return without rewriting the history.
"""
from math import fsum, sqrt

from .school10 import require


def _width(x):
    require(type(x) is int and x > 0, "expected positive width")


def _name(x):
    require(type(x) is str and x.strip(), "expected nonempty name")


def _round_loss(pair, delay):
    require(type(pair) in (tuple, list) and len(pair) == 2, "expected two checks")
    for x in pair:
        require(x is None or (type(x) in (int, float) and 0 <= x <= 1), "invalid Brier loss")
    first, later = pair
    if not delay or later is None:
        return first
    return later if first is None else (first + later)/2


def _ranks(keys, history, explore, delay, *, widths):
    """Treat each round as one observation, even if both checks have arrived."""
    require(type(history) is list, "expected completed rounds")
    require(type(explore) is bool and type(delay) is bool, "expected boolean controls")
    samples = {key: ([], []) for key in keys}
    last = {}
    for i, row in enumerate(history):
        if widths:
            require(type(row) in (tuple, list) and len(row) == 3, "expected width and checks")
            _width(row[0])
            entries = ((row[0], row[1:]),)
        else:
            require(type(row) is dict, "expected checked names")
            entries = row.items()
        weight = .9**(len(history)-1-i)
        for key, pair in entries:
            if not widths:
                _name(key)
            loss = _round_loss(pair, delay)
            if key in samples:
                # A recorded test still occurred even if its labels were revoked.
                last[key] = i
                if loss is not None:
                    errors, weights = samples[key]
                    weights.append(weight)
                    errors.append(weight*loss)

    ranks = {}
    for key, (errors, weights) in samples.items():
        total = fsum(weights)
        score = (.5 + fsum(errors))/(2 + total)
        if explore:
            score -= .06/sqrt(1 + total)
        ranks[key] = round(score, 12)
    return ranks, last


def allocate(widths, history, *, explore=True, delay=True):
    """Select a funded width. Ties prefer the middle entry, then input order."""
    require(type(widths) is tuple and widths, "expected funded widths")
    for w in widths:
        _width(w)
    require(all(a < b for a, b in zip(widths, widths[1:])), "expected increasing widths")
    ranks, _ = _ranks(widths, history, explore, delay, widths=True)
    middle = widths[len(widths)//2]
    return min(widths, key=lambda w: (ranks[w], w != middle))


def shortlist(names, history, size, *, explore=True, delay=True):
    """Reserve the last test for the oldest overdue alternative when exploring."""
    require(type(names) is tuple and names, "expected candidates")
    for name in names:
        _name(name)
    require(len(names) == len(set(names)), "duplicate name")
    require(type(size) is int and 1 <= size <= len(names), "invalid shortlist size")
    ranks, last = _ranks(names, history, explore, delay, widths=False)
    chosen = sorted(names, key=ranks.__getitem__)[:size]
    if explore:
        leading = set(chosen[:-1])
        oldest = min((k for k in names if k not in leading), key=lambda k: last.get(k, -1))
        if oldest not in last or len(history)-last[oldest] >= len(names):
            chosen[-1] = oldest
    return tuple(chosen)
