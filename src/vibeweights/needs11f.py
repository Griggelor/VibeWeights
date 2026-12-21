"""PT11F. Estimate what a recipient will ask about from past acceptance bits.

The host supplies a separate history for each direction. A bit means a question
was selected. It conveys neither a teacher label nor a measured learning gain.
"""
from math import fsum, sqrt

from .questions11f import BUDGET, SIZE
from .school10 import require

WINDOW = 8
PREFERRED = 6


def _validate(pool, history):
    seen = set()

    def observe(x):
        require(type(x) is tuple and len(x) == 4 and x[3] == 1 and
                all(type(v) in (float, int) and -1 <= v <= 1 for v in x),
                "expected bare switch coordinates")
        require(x not in seen, "repeated or already observed question")
        seen.add(x)

    require(type(pool) is list and len(pool) == SIZE, "wrong menu size")
    for x in pool:
        observe(x)
    require(type(history) is list, "expected completed rounds")
    for group in history:
        require(type(group) is list and len(group) == BUDGET, "incomplete feedback")
        for item in group:
            require(type(item) in (tuple, list) and len(item) == 2 and
                    type(item[1]) is bool, "expected one acceptance bit per question")
            observe(item[0])


def _features(point):
    x, y, z, _ = point
    return (1., x, y, z, x*x, y*y, z*z, x*y, x*z, y*z)


def _dot(left, right):
    return fsum(a*b for a, b in zip(left, right, strict=True))


def _fit(history):
    rows = [(_features(x), float(bit)) for group in history[-WINDOW:] for x, bit in group]
    vectors, target = zip(*rows)
    columns = list(zip(*vectors, strict=True))
    n = len(columns)
    # X^T X + I is positive definite even on a line. Penalize the intercept too.
    lower = []
    for i, col in enumerate(columns):
        row = []
        for j in range(i):
            term = _dot(col, columns[j]) - _dot(row, lower[j][:j])
            row.append(term / lower[j][j])
        diagonal = 1. + _dot(col, col) - _dot(row, row)
        require(diagonal > 0., "invalid Cholesky pivot")
        lower.append(row + [sqrt(diagonal)])

    intermediate = []
    for i, col in enumerate(columns):
        rhs = _dot(col, target) - _dot(lower[i][:i], intermediate)
        intermediate.append(rhs / lower[i][i])
    weights = [0.] * n
    for i in reversed(range(n)):
        rhs = intermediate[i] - fsum(lower[j][i]*weights[j] for j in range(i+1, n))
        weights[i] = rhs / lower[i][i]
    return weights


def propose(pool, history):
    """Offer six highest estimated acceptance scores and two remaining iid slots."""
    _validate(pool, history)
    if not history:
        return list(range(BUDGET))
    weights = _fit(history)
    scores = [round(_dot(_features(x), weights), 12) for x in pool]
    best = sorted(range(SIZE), key=lambda i: (-scores[i], i))[:PREFERRED]
    # Explore in the original random order. Do not rank the remaining slots.
    extra = [i for i in range(SIZE) if i not in best][:BUDGET-PREFERRED]
    return sorted(best + extra)
