"""Deterministic, model-agnostic active probing baseline.

Each operand is explored independently.  Large unexplored intervals compete with
observed changes; a change gets extra attention without excluding discovery of
bounded ranges elsewhere.  Only exact ordered pairs are considered blocked.
"""


def choose(limit, history, blocked):
    """Return an unused legal (axis, small) or (small, axis) pair."""
    used = set(blocked)
    used.update(pair for pair, _ in history)
    observations = [[], []]
    counts = [0, 0]
    for a, b in used:
        if 6 <= a <= limit and 2 <= b <= 5:
            counts[0] += 1
        elif 2 <= a <= 5 and 6 <= b <= limit:
            counts[1] += 1
    for (a, b), residual in history:
        if 6 <= a <= limit and 2 <= b <= 5:
            observations[0].append((a, b, residual))
        elif 2 <= a <= 5 and 6 <= b <= limit:
            observations[1].append((b, a, residual))

    # Prefer the less sampled operand; ties are broken consistently.
    axes = sorted((0, 1), key=lambda i: (counts[i], i))
    for direction in axes:
        obs = observations[direction]
        positions = sorted({6, limit, *(x for x, _, _ in obs)})
        seen_positions = {x for x, _, _ in obs}
        # Endpoint checks are useful for monotone steps; leave intervals for
        # exploration even when both endpoint responses agree.
        targets = []
        for endpoint in (limit, 6):
            if endpoint not in seen_positions:
                targets.append(((limit + 1) * (4 if endpoint == limit else 3), endpoint))
        by_position = {}
        for x, small, residual in obs:
            by_position.setdefault(x, []).append((small, residual))
        for lo, hi in zip(positions, positions[1:]):
            if hi - lo <= 1:
                continue
            width = hi - lo
            bonus = 1.0
            # Both raw and normalized responses must differ: this accommodates
            # constant and small-operand-scaled effects without mistaking a
            # change of the small factor alone for an axis boundary.
            if lo in by_position and hi in by_position:
                left = by_position[lo][-1]
                right = by_position[hi][-1]
                raw = abs(left[1] - right[1])
                scaled = abs(left[1] / left[0] - right[1] / right[0])
                if raw >= 2 and scaled >= 0.5:
                    bonus = 2.0
            targets.append((width * bonus, (lo + hi) // 2))
        # Stable tie break favors lower coordinates, useful for threshold edges.
        targets.sort(key=lambda item: (-item[0], item[1]))
        # Rotate the small factor by axis count, making scaling distinguishable.
        for _, x in targets:
            for offset in range(4):
                small = 2 + (counts[direction] + offset) % 4
                pair = (x, small) if direction == 0 else (small, x)
                if pair not in used:
                    return pair
        # Even with all interval midpoints occupied, exhaust legal pairs before
        # trying the other direction or reporting exhaustion.
        for x in range(6, limit + 1):
            for small in range(2, 6):
                pair = (x, small) if direction == 0 else (small, x)
                if pair not in used:
                    return pair
    raise ValueError('no unblocked legal pair remains')
