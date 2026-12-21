"""PT11G. Select practice sources using one head's completed progress checks."""
from math import fsum

from .school10 import require

SOURCES = ("own", "peer", "mix", "make")
_WINDOW = 8


def gain(before, after, answers):
    """Mean Brier loss reduction on the same pair of fresh probes."""
    for probabilities in (before, after):
        require(type(probabilities) in (list, tuple) and len(probabilities) == 2 and
                all(type(p) in (int, float) and 0 <= p <= 1 for p in probabilities),
                "expected two probabilities")
    require(type(answers) in (list, tuple) and len(answers) == 2 and
            all(type(y) is int and y in (0, 1) for y in answers), "expected two labels")
    return fsum((p-y)**2 - (q-y)**2
                for p, q, y in zip(before, after, answers, strict=True)) / 2


def _validate(history):
    require(type(history) is list, "expected completed rounds")
    for item in history:
        require(type(item) in (tuple, list) and len(item) == 2 and
                type(item[0]) is str and item[0] in SOURCES and
                (item[1] is None or type(item[1]) in (int, float) and -1 <= item[1] <= 1),
                "expected a source and measured or withdrawn gain")


def _mean(history, source):
    # A withdrawn probe preserves the round count but contributes no observation.
    values = [value for arm, value in history if arm == source and value is not None][-_WINDOW:]
    return fsum(values) / (len(values) + 1)


def estimate(history, source):
    """Use up to eight observations of this source plus one neutral prior."""
    _validate(history)
    require(type(source) is str and source in SOURCES, "unknown source")
    return _mean(history, source)


def select(mode, history, order):
    """Select before observing the current lesson or its progress probes."""
    _validate(history)
    require(type(order) is tuple and len(order) == len(SOURCES) and
            all(type(s) is str for s in order) and set(order) == set(SOURCES),
            "expected a permutation of the sources")
    require(type(mode) is str and mode in SOURCES + ("cycle", "progress", "reverse"),
            "unknown source selection mode")
    if mode in SOURCES:
        return mode
    n = len(history)
    if mode == "cycle" or n < len(order):
        return order[n % len(order)]
    if n + 1 in (5, 10, 15, 20):
        return order[(n + 1) // 5 - 1]
    best = max if mode == "progress" else min
    return best(order, key=lambda source: round(_mean(history, source), 12))
