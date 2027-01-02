"""Label-free operations on binary hypotheses over six input coordinates.

Prediction for format(i, '06b') occupies bit i. All randomness belongs to
the caller. Keep the opcode order stable when extending seeded programs.
"""
from random import Random


OPS = ('permute', 'flip', 'negate', 'and', 'or', 'xor', 'branch', 'majority',
       'simplify', 'mutate', 'threshold', 'count')
_FULL = (1 << 64) - 1
_STEPS = (32, 16, 8, 4, 2, 1)
_AXES = tuple(sum(1 << i for i in range(64) if i & step) for step in _STEPS)


def basis() -> tuple[int, ...]:
    """Coordinate projections, most significant input bit first."""
    return _AXES


def _permute(a: int, rng: Random) -> int:
    # Fisher-Yates on coordinates. A swap exchanges only rows with unequal
    # bits on the two axes. The row with the high axis clear comes first.
    for i in range(5, 0, -1):
        j = rng.randrange(i + 1)
        if i != j:
            distance = _STEPS[j] - _STEPS[i]
            pairs = _AXES[i] & ~_AXES[j]
            diff = (a ^ (a >> distance)) & pairs
            a ^= diff | (diff << distance)
    return a


def _simplify(a: int, rng: Random) -> int:
    if a in (0, _FULL):
        return a
    # Freeze a genuinely influential coordinate, copying the selected
    # half of the cube over its opposite half.
    for i in rng.sample(range(6), 6):
        step = _STEPS[i]
        diff = (a ^ (a << step)) & _AXES[i]
        if diff:
            return a ^ (diff >> step if rng.getrandbits(1) else diff)
    raise AssertionError('nonconstant hypothesis without an active coordinate')


def _group(exact: bool, rng: Random) -> int:
    """Generate a fresh hypothesis from a random nontrivial input subset."""
    size = rng.randrange(2, 7)
    axes = rng.sample(_AXES, size)
    k = rng.randrange(size + 1) if exact else rng.randrange(1, size + 1)
    # Bucket n holds all rows with exactly n ones in the axes seen so far.
    buckets = [_FULL] + [0] * size
    for end, mask in enumerate(axes, 1):
        for n in range(end, 0, -1):
            buckets[n] = (buckets[n] & ~mask) | (buckets[n-1] & mask)
        buckets[0] &= ~mask
    return buckets[k] if exact else sum(buckets[k:])  # disjoint row sets


def apply(op: str, a: int, b: int, rng: Random) -> int:
    """Transform a, combine a and b, or generate a new count/threshold rule."""
    if type(a) is not int or type(b) is not int or not (0 <= a <= _FULL and 0 <= b <= _FULL):
        raise ValueError('expected two unsigned 64-bit hypotheses')
    if op == 'permute':
        return _permute(a, rng)
    if op == 'flip':
        i = rng.randrange(6)
        mask, step = _AXES[i], _STEPS[i]
        return ((a & mask) >> step) | ((a & ~mask) << step)
    if op == 'negate':
        return a ^ _FULL
    if op == 'and':
        return a & b
    if op == 'or':
        return a | b
    if op == 'xor':
        return a ^ b
    if op == 'branch':
        mask = rng.choice(_AXES)
        return (a & mask) | (b & ~mask)
    if op == 'majority':
        return (a & b) | ((a ^ b) & rng.choice(_AXES))
    if op == 'simplify':
        return _simplify(a, rng)
    if op == 'mutate':
        return a ^ (1 << rng.randrange(64))
    if op in ('threshold', 'count'):
        return _group(op == 'count', rng)
    raise ValueError(f'unknown dream operation {op!r}')
