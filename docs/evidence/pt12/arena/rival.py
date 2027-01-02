"""Deterministic, model-independent exploration for rectangular integer domains.

The policy uses the observed residuals only to propose counterfactual midpoints;
it never predicts the answer.  A sparse, expanding grid supplies coverage when
there is no useful observed contrast.  No state is retained between calls.
"""


def _legal(a, b, A, B):
    return 2 <= a <= A and 2 <= b <= B and (min(a, b) <= 5 or a % 4 == 0 or b % 4 == 0)


def _aligned_mid(lo, hi, other):
    mid = (lo + hi) // 2
    if other > 5 and other % 4:
        mid = ((mid + 2) // 4) * 4
    return mid


def choose(bounds, history, blocked):
    """Return a legal fresh ``(a, b)``; raise ValueError if none exists.

    ``history`` contains chronological ``((a, b), residual)`` entries.  It may
    contain points outside the current rectangle; they are ignored in scoring.
    All tie breaks are numeric, independent of set/dict insertion order.
    """
    A, B = bounds
    used = set(blocked)
    observed = [(a, b, r) for (a, b), r in history if 2 <= a <= A and 2 <= b <= B]
    occupied = sorted({(a, b) for a, b in used if 2 <= a <= A and 2 <= b <= B}
                      | {(a, b) for a, b, _ in observed})

    def fresh(a, b):
        return _legal(a, b, A, B) and (a, b) not in used and (a, b) not in occupied_set

    occupied_set = set(occupied)
    # Adjacent observations on an identical slice isolate one coordinate.  A
    # midpoint narrows any observed change, including negative corrections.
    contrasts = []
    for axis in (0, 1):
        slices = {}
        for a, b, r in observed:
            fixed, varying = (b, a) if axis == 0 else (a, b)
            slices.setdefault(fixed, []).append((varying, r))
        for fixed, values in slices.items():
            values.sort()
            for (lo, rlo), (hi, rhi) in zip(values, values[1:]):
                if hi - lo < 2 or rlo == rhi:
                    continue
                mid = _aligned_mid(lo, hi, fixed)
                p = (mid, fixed) if axis == 0 else (fixed, mid)
                if lo < mid < hi and fresh(*p):
                    # Relative change keeps the heuristic invariant to units.
                    contrast = abs(rhi-rlo) / (1 + abs(rhi) + abs(rlo))
                    width = (hi-lo) / ((A-2) if axis == 0 else (B-2))
                    contrasts.append((contrast * width, p))

    # Interleave independent bisections with broad exploration.  The phase is
    # derived from all blocked points, not from assumptions about call count.
    if contrasts and len(used) % 3 == 0:
        return max(contrasts, key=lambda x: (x[0], -x[1][0], -x[1][1]))[1]

    def grid(limit):
        values = {2, 3, 4, 5, limit, max(2, limit-1)}
        for i in range(17):
            x = 2 + (limit-2)*i//16
            values.update((x, min(limit, max(2, (x//4)*4))))
        return sorted(x for x in values if 2 <= x <= limit)

    xs, ys = grid(A), grid(B)
    candidates = {(a, b) for a in xs for b in ys if fresh(a, b)}
    # Reuse actual coordinates to obtain controlled one-axis comparisons.
    for a, b, _ in observed:
        candidates.update((a, y) for y in ys if fresh(a, y))
        candidates.update((x, b) for x in xs if fresh(x, b))
    if candidates:
        def score(p):
            a, b = p
            if not occupied:
                return (1.0, a+b, a, b)
            # Nearest-neighbour coverage prevents sampling one corner repeatedly.
            nearest = min(((a-x)/(A-2))**2 + ((b-y)/(B-2))**2 for x, y in occupied)
            return (nearest, a+b, a, b)
        return max(candidates, key=score)

    # The sparse candidate grid can be exhausted while legal points remain.
    for a in range(2, A+1):
        for b in range(2, B+1):
            if fresh(a, b):
                return a, b
    raise ValueError('no fresh legal pair')
