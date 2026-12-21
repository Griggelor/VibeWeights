"""PT11C choice of eight unlabeled switch observations from an IID pool."""
import math

import trial_rates07
from vibeweights.school10 import require

MODES = ("random", "uncertain", "diverse")


def validate(model, pool):
    """Check a PT11C switch model and unlabeled candidate pool before scoring."""
    require(type(pool) is list and len(pool) == 32, "expected 32 candidates")
    for x in pool:
        require(type(x) is tuple and len(x) == 4 and
                all(type(v) in (float, int) and -1 <= v <= 1 for v in x) and
                x[3] == 1 and any(x[:3]), "expected nonzero signal with unit bias")
    require(len(set(pool)) == 32, "repeated candidate")
    # PT07's zip and clipping could hide missing or non-finite parameters.
    require(isinstance(model, dict) and isinstance(model.get("heads"), dict),
            "missing switch model")
    shared, head = model.get("shared"), model["heads"].get("switch")
    width = trial_rates07.WIDTH
    require(isinstance(shared, (list, tuple)) and len(shared) == width and
            isinstance(head, (list, tuple)) and len(head) == width+1 and
            all(isinstance(row, (list, tuple)) and len(row) == 4 for row in shared)
            and all(type(v) in (float, int) and math.isfinite(v)
                    for row in (*shared, head) for v in row), "invalid switch model")


def _distance(left, right):
    # Opposite directions carry redundant evidence for a homogeneous boundary.
    dot = sum(a*b for a, b in zip(left, right, strict=True))
    return max(0., 1.-abs(dot))


def choose(model, pool, mode):
    """Return original pool indices in teaching order. Every arm scores all 32."""
    require(mode in MODES, "unknown question policy")
    validate(model, pool)
    margins = []
    for x in pool:
        _, p = trial_rates07.forward(model, "switch", x)
        require(type(p) in (float, int) and 0 <= p <= 1, "invalid switch probability")
        margins.append(abs(p-.5))
    if mode == "random":
        return list(range(8))
    ranked = sorted(range(32), key=margins.__getitem__)
    if mode == "uncertain":
        return sorted(ranked[:8])

    directions = {}
    for i in ranked[:16]:
        signal = pool[i][:3]
        norm = math.hypot(*signal)
        directions[i] = tuple(v/norm for v in signal)
    selected = [ranked[0]]
    nearest = {i:1. for i in ranked[1:16]}
    while len(selected) < 8:
        last = directions[selected[-1]]
        for i in nearest:
            nearest[i] = min(nearest[i], _distance(directions[i], last))
        pick = min(nearest, key=lambda i: (-nearest[i], margins[i], i))
        selected.append(pick)
        del nearest[pick]
    return sorted(selected)
