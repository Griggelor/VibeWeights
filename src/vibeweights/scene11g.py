"""PT11G. Three tanks of unit size share a total capacity of 1.65.

A normalized coordinate x represents a fill level (x+1)/2. Real observations
must fit. A proposed mix can overflow and still costs one teacher request.
"""
from math import fsum

from .questions11f import BUDGET, SIZE, _rank
from .request11f import axis_or_none, need, suggest
from .school10 import require

SOURCES = ("own", "peer", "mix", "make")
LIMIT = .3


def feasible(point):
    """Check both the bare input format and the total amount before teaching."""
    return (type(point) is tuple and len(point) == 4 and
            all(type(v) in (float, int) and -1 <= v <= 1 for v in point) and
            point[3] == 1 and fsum(point[:3]) <= LIMIT)


def draw(r, axis=None):
    """Shrink the specified coordinate before rejection sampling."""
    axis_or_none(axis)
    require(callable(getattr(r, "uniform", None)), "missing random stream")
    while True:
        xyz = [r.uniform(-1., 1.) for _ in range(3)]
        require(all(type(v) in (float, int) and -1 <= v <= 1 for v in xyz),
                "invalid draw")
        if axis is not None:
            xyz[axis] *= .1
        point = (*xyz, 1.)
        if feasible(point):
            return point


def _observations(pool, sizes):
    require(type(pool) is list and len(pool) in sizes, "wrong menu size")
    require(all(map(feasible, pool)), "impossible observation")
    require(len(set(pool)) == len(pool), "duplicate observation")


def missing(pool):
    """Reuse the F6 decision on the learner's own observations only."""
    _observations(pool, (SIZE,))
    return need(pool)


def offer(pool, axis):
    """Return canonical indices for the PT11F inbox."""
    _observations(pool, (SIZE,))
    return suggest(pool, axis)


def candidates(source, own, extra, axis):
    """Keep proposals in source order. Never clip a borrowed coordinate."""
    require(type(source) is str and source in SOURCES, "unknown source")
    axis_or_none(axis)
    _observations(own, (SIZE,))
    _observations(extra, (0, BUDGET) if source in ("own", "make") else (BUDGET,))
    if source == "own":
        return own.copy()
    if source == "peer":
        return extra.copy()
    if axis is None:
        return own[:BUDGET]

    result = []
    for i, x in enumerate(own[:BUDGET]):
        if source == "mix":
            value = extra[i][axis]
        else:
            other = fsum(x[:axis] + x[axis+1:3])
            # Reserve a small margin below the boundary for roundoff.
            value = max(-1., min(1., LIMIT-other-1.e-10)) if i % 2 else -1.
        result.append(x[:axis] + (value,) + x[axis+1:])
    return result


def _order(probs, n):
    require(type(probs) is list and len(probs) == n and
            all(type(p) in (float, int) and 0 <= p <= 1 for p in probs),
            "expected one local prediction per input")
    return _rank(probs)


def choose(source, own, extra, axis, p, q):
    """Select six distinct questions, using only the recipient's predictions."""
    proposals = candidates(source, own, extra, axis)
    local_order = _order(p, SIZE)
    proposal_order = _order(q, len(proposals))
    if source == "own":
        return [own[i] for i in sorted(local_order[:6])]

    local_ids = local_order[:3]
    used = {own[i] for i in local_ids}
    other_ids = []
    for i in proposal_order:
        if proposals[i] not in used:
            used.add(proposals[i])
            other_ids.append(i)
            if len(other_ids) == 3:
                break
    # Distinct observations can collapse to one point after substitution.
    for i in local_order[3:]:
        if len(used) == 6:
            break
        if own[i] not in used:
            local_ids.append(i)
            used.add(own[i])
    return ([own[i] for i in sorted(local_ids)] +
            [proposals[i] for i in sorted(other_ids)])
