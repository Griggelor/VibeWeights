"""Controlled shift and scale experiments with invariant data partitions.

partition() hashes normalized differences and size, ignoring sign and boundary.
It is invariant under common translations, positive integer scaling, sign flips,
and boundary-only changes. Thus related cases always share a partition, even
across worlds. Sampling is deterministic and bounded; rare requests can fail.
"""
import hashlib
import math
import random
import re

WORLDS = frozenset(('classic', 'plus', 'bounce', 'cap', 'anchor', 'reverse', 'floor'))
KINDS = frozenset(('train', 'probe', 'stream', 'shift', 'scale', 'boundary'))


def truth(x, world):
    if world not in WORLDS:
        raise ValueError('unknown world')
    source, gate, old, sign, size, boundary, goal = x
    if sign not in (-1, 1):
        raise ValueError('invalid sign')
    active = source >= gate
    final = old
    if active:
        step = old + sign * size
        if world == 'plus':
            final = step + source - gate
        elif world == 'bounce':
            final = boundary + abs(step - boundary)
        elif world == 'cap':
            final = min(boundary, step)
        elif world == 'floor':
            final = max(boundary, step)
        elif world == 'reverse':
            final = old - sign * size
        else:
            final = step
    return int(final >= (14 if world == 'anchor' else goal)), int(active)


def partition(x):
    """Return the invariant partition of x: train, probe, stream, shift, scale or boundary.

    Hashes (gate-source, old-source, goal-source, size) divided by their
    greatest common divisor. Boundary and sign are deliberately omitted.
    """
    source, gate, old, _, size, _, goal = x
    values = (gate - source, old - source, goal - source, size)
    divisor = math.gcd(*values) or 1
    key = ','.join(str(v // divisor) for v in values).encode('ascii')
    bucket = int.from_bytes(hashlib.sha256(key).digest()[:8], 'big') % 16
    return ('probe', 'stream', 'shift', 'scale', 'boundary')[bucket] if bucket < 5 else 'train'


def _sample(rng):
    source, gate, old, boundary, goal = (rng.randint(3, 25) for _ in range(5))
    return source, gate, old, rng.choice((-1, 1)), rng.randint(1, 8), boundary, goal


def _translated(x, delta):
    return tuple(v if i in (3, 4) else v + delta for i, v in enumerate(x))


def pairs(seed, world, kind, n):
    """Return n labeled pairs; train/probe/stream translate by ±2..6.

    shift translates by +31, scale doubles all values except sign, and boundary
    adds 8 only to boundary. Each kind uses its own invariant partition. For cap/bounce boundary
    pairs, half change the first label (rounded down for odd n). Other kinds
    balance the four possible labels of the first case to within one example.
    n must be between 0 and 10000. Sampling is bounded and may raise RuntimeError.
    """
    if world not in WORLDS or kind not in KINDS:
        raise ValueError('unknown world or kind')
    if not isinstance(n, int) or isinstance(n, bool) or not 0 <= n <= 10000:
        raise ValueError('n must be an integer from 0 to 10000')
    rng = random.Random(seed)
    target = kind
    boundary_balance = kind == 'boundary' and world in ('cap', 'bounce')
    # Randomize remainder assignment to avoid systematically favoring a label.
    groups = [False, True] if boundary_balance else [(0, 0), (0, 1), (1, 0), (1, 1)]
    if not boundary_balance:
        rng.shuffle(groups)
    quotas = {group: n // len(groups) + (i < n % len(groups)) for i, group in enumerate(groups)}
    result, seen = [], set()
    for _ in range(max(10000, n * 5000)):
        if len(result) == n:
            break
        x = _sample(rng)
        if partition(x) != target or x in seen:
            continue
        if kind in ('train', 'probe', 'stream'):
            other = _translated(x, rng.choice((-1, 1)) * rng.randint(2, 6))
        elif kind == 'shift':
            other = _translated(x, 31)
        elif kind == 'scale':
            other = tuple(v if i == 3 else 2 * v for i, v in enumerate(x))
        else:
            other = x[:5] + (x[5] + 8,) + x[6:]
        y, y2 = truth(x, world), truth(other, world)
        group = (y[0] != y2[0]) if boundary_balance else y
        if quotas[group]:
            quotas[group] -= 1
            seen.add(x)
            result.append(((x, y), (other, y2)))
    if len(result) != n:
        raise RuntimeError('sampling limit reached')
    return result


def render(x, verb, style):
    if style not in (0, 1, 2):
        raise ValueError('unknown style')
    if not isinstance(verb, str) or not re.fullmatch(r'[^\W\d_]+', verb, re.UNICODE):
        raise ValueError('verb must be a single word')
    source, gate, old, sign, size, boundary, goal = x
    if sign not in (-1, 1):
        raise ValueError('invalid sign')
    if style == 0:
        return (f'Wenn Quelle {source} mindestens Schwelle {gate} erreicht, {verb} der Wert {old} '
                f'um {size}, die Grenze ist {boundary} und das Ziel ist {goal}.')
    if style == 1:
        return (f'Das Ziel ist {goal} und die Grenze ist {boundary}, bei Quelle {source} '
                f'und Schwelle {gate} {verb} der Wert {old} um {size}.')
    return (f'Um {size} {verb} der Wert {old}, falls Quelle {source} die Schwelle {gate} '
            f'erreicht, das Ziel ist {goal} und die Grenze ist {boundary}.')


_N = r'(-?\d+)'
_V = r'([^\W\d_]+)'
_PATTERNS = (
    re.compile(r'Wenn Quelle ' + _N + r' mindestens Schwelle ' + _N + r' erreicht, ' + _V + r' der Wert ' + _N + r' um ' + _N + r', die Grenze ist ' + _N + r' und das Ziel ist ' + _N + r'\.'),
    re.compile(r'Das Ziel ist ' + _N + r' und die Grenze ist ' + _N + r', bei Quelle ' + _N + r' und Schwelle ' + _N + r' ' + _V + r' der Wert ' + _N + r' um ' + _N + r'\.'),
    re.compile(r'Um ' + _N + r' ' + _V + r' der Wert ' + _N + r', falls Quelle ' + _N + r' die Schwelle ' + _N + r' erreicht, das Ziel ist ' + _N + r' und die Grenze ist ' + _N + r'\.'),
)


def parse(text, meanings):
    if not isinstance(text, str):
        return None
    for style, pattern in enumerate(_PATTERNS):
        match = pattern.fullmatch(text)
        if match:
            if style == 0:
                source, gate, verb, old, size, boundary, goal = match.groups()
            elif style == 1:
                goal, boundary, source, gate, verb, old, size = match.groups()
            else:
                size, verb, old, source, gate, goal, boundary = match.groups()
            sign = meanings.get(verb)
            if sign not in (-1, 1) or isinstance(sign, bool):
                return None
            return (int(source), int(gate), int(old), sign, int(size), int(boundary), int(goal))
    return None
