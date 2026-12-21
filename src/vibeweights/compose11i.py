"""PT11I. Propose a longer program from this head's own completed trials.

The host provides gains relative to waiting. A proposal conveys neither
approval to execute it nor permission to extend the current trial budget.
"""
from math import fsum

from .school10 import require


def _observations(primitives, history):
    require(type(primitives) is tuple and
            all(type(p) is str and p.strip() for p in primitives),
            "expected primitive names")
    allowed = set(primitives)
    require(len(allowed) == len(primitives), "duplicate primitive")
    require(type(history) is list, "expected completed rounds")
    observed = {}
    for completed in history:
        require(type(completed) is dict, "expected program gains")
        for program, gain in completed.items():
            require(type(program) is tuple and program and
                    all(type(p) is str and p in allowed for p in program),
                    "invalid program")
            require(type(gain) in (float, int) and -1 <= gain <= 1, "invalid gain")
            observed.setdefault(program, []).append(gain)
    return observed


def propose(primitives, history, budget, randomizer=None):
    """Offer one extension within this trial's budget, or None without a pair.

    Prefixes follow first observation order. Suffixes follow primitive order
    and need their own single-step evidence. Empty rounds contribute nothing.
    """
    require(type(budget) is int and budget > 0, "expected a positive trial budget")
    require(randomizer is None or callable(getattr(randomizer, "choice", None)),
            "expected a randomizer with choice")
    observed = _observations(primitives, history)
    prefixes = [program for program in observed if len(program) < budget]
    suffixes = [(p,) for p in primitives if (p,) in observed]
    if not prefixes or not suffixes:
        return None

    if randomizer is not None:
        # Row-major indexing samples the same ordered product without storing it.
        index = randomizer.choice(range(len(prefixes)*len(suffixes)))
        i, j = divmod(index, len(suffixes))
        return prefixes[i] + suffixes[j]

    estimates = {program: fsum(gains)/(2 + len(gains))
                 for program, gains in observed.items()}
    best, high = None, -float("inf")
    for prefix in prefixes:
        for suffix in suffixes:
            program = prefix + suffix
            trials = len(observed.get(program, ()))
            value = (estimates[prefix] + estimates[suffix])/2 + .05/(1 + trials)
            rank = round(value, 12)
            if rank > high:
                best, high = program, rank
    return best
