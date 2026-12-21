"""PT11E. Propose a restricted transfer, then search for counterexamples."""
import math

from .school10 import require


def _pairs(rows):
    require(type(rows) in (tuple, list), "expected paired observations")
    for pair in rows:
        require(type(pair) in (tuple, list) and len(pair) == 2 and
                all(v is None or (type(v) is int and v in (0, 1)) for v in pair),
                "expected two binary observations or withdrawals")


def propose(labels):
    """Only one nonconstant plane may support agreement or inversion."""
    require(type(labels) in (tuple, list) and len(labels) == 3, "missing plane")
    matches = []
    withdrawn = False
    for axis, rows in enumerate(labels):
        _pairs(rows)
        require(len(rows) == 8, "expected eight calibration pairs")
        if any(None in pair for pair in rows):
            withdrawn = True
            continue
        if len({a for a, _ in rows}) != 2 or len({b for _, b in rows}) != 2:
            continue
        flips = sum(a != b for a, b in rows)
        if flips in (0, 8):
            matches.append((axis, flips == 8))
    # A missing answer on a different plane can hide competing evidence.
    return matches[0] if not withdrawn and len(matches) == 1 else None


def confirm(proposal, answers):
    """Check all additional evidence. A counterexample revokes the proposal."""
    _pairs(answers)
    if (type(proposal) not in (tuple, list) or len(proposal) != 2 or
            type(proposal[0]) is not int or proposal[0] not in range(3) or
            type(proposal[1]) is not bool or len(answers) not in (8, 16)):
        return None
    axis, inverse = proposal
    if all(a is not None and b is not None and (a != b) == inverse for a, b in answers):
        return axis, inverse
    return None


def _unit(point):
    require(type(point) is tuple and len(point) == 3 and
            all(type(v) in (int, float) and math.isfinite(v) for v in point),
            "expected three finite coordinates")
    scale = max(map(abs, point))
    require(scale > 0, "missing direction")
    scaled = tuple(v/scale for v in point)
    norm = math.hypot(*scaled)
    return tuple(v/norm for v in scaled)


def choose(seen, candidates, count):
    """Greedy angular coverage of one coordinate plane, in selection order.

    The nearest point maximizes the cosine. Keep its sign so the opposite
    direction remains a new test. Round only to break numerical ties.
    """
    require(type(seen) is list and type(candidates) is list and
            type(count) is int and 0 <= count <= len(candidates), "invalid question budget")
    known = [_unit(x) for x in seen]
    points = [_unit(x) for x in candidates]
    require(any(all(x[j] == 0 for x in seen+candidates) for j in range(3)),
            "mixed calibration planes")
    nearest = dict.fromkeys(range(len(points)), -1.)

    def observe(x):
        for i in nearest:
            cosine = sum(a*b for a, b in zip(x, points[i], strict=True))
            nearest[i] = max(nearest[i], cosine)

    for x in known:
        observe(x)
    indices = []
    for _ in range(count):
        i = min(nearest, key=lambda j: (round(nearest[j], 12), j))
        require(round(nearest[i], 12) < 1., "no new direction")
        indices.append(i)
        del nearest[i]
        observe(points[i])
    return indices
