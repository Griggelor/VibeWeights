"""Deterministic, disjoint examples for the VibeWeights task.

The split partition is based on the six unsigned numeric fields, so a sign
counterfactual never crosses a split.  Generation uses bounded rejection
sampling; requests must be multiples of four and at most 10,000 examples.
"""

import hashlib
import random
import re

WORLDS = frozenset(('classic', 'plus', 'reverse', 'bounce', 'cap'))
SPLITS = frozenset(('train', 'probe', 'near', 'far'))


def truth(x, world):
    """Return (goal reached, guard active) for the seven-integer tuple x."""
    if world not in WORLDS:
        raise ValueError('unknown world')
    source, gate, old, sign, size, boundary, goal = x
    if sign not in (-1, 1):
        raise ValueError('sign must be -1 or 1')
    active = source >= gate
    final = old
    if active:
        step = old + sign * size
        if world == 'classic':
            final = step
        elif world == 'plus':
            final = step + source - gate
        elif world == 'reverse':
            final = old - sign * size
        elif world == 'bounce':
            final = boundary + abs(step - boundary)
        else:
            final = min(boundary, step)
    return int(final >= goal), int(active)


def _partition(x):
    # Excluding sign keeps both members of a counterfactual pair together.
    raw = ','.join(str(v) for i, v in enumerate(x) if i != 3).encode('ascii')
    bucket = int.from_bytes(hashlib.sha256(raw).digest()[:8], 'big') % 16
    return 'pairs' if bucket == 0 else 'probe' if bucket == 1 else 'near' if bucket < 4 else 'train'


def _candidate(rng, far=False):
    low, high = (32, 54) if far else (3, 25)
    source, gate, old, boundary, goal = (rng.randint(low, high) for _ in range(5))
    return source, gate, old, rng.choice((-1, 1)), rng.randint(1, 8), boundary, goal


def batch(seed, world, split, n):
    """Generate n distinct examples, equally distributed over all four labels.

    n must be a nonnegative multiple of four, at most 10,000. Far examples
    have shifted scalar ranges and exclude the reserved counterfactual bucket.
    """
    if world not in WORLDS or split not in SPLITS:
        raise ValueError('unknown world or split')
    if not isinstance(n, int) or isinstance(n, bool) or n < 0 or n % 4 or n > 10000:
        raise ValueError('n must be a multiple of four between 0 and 10000')
    rng = random.Random(seed)
    quotas = {(a, b): n // 4 for a in (0, 1) for b in (0, 1)}
    examples, seen = [], set()
    for _ in range(max(10000, n * 1000)):
        if len(examples) == n:
            break
        x = _candidate(rng, split == 'far')
        part = _partition(x)
        if (split == 'far' and part == 'pairs') or (split != 'far' and part != split) or x in seen:
            continue
        label = truth(x, world)
        if quotas[label]:
            quotas[label] -= 1
            seen.add(x)
            examples.append((x, label))
    if len(examples) != n:
        raise RuntimeError('sampling limit reached')
    return examples


def pairs(seed, world, n=64):
    """Return n goal-flipping and n goal-stable active sign counterfactuals."""
    if world not in WORLDS:
        raise ValueError('unknown world')
    if not isinstance(n, int) or isinstance(n, bool) or not 0 <= n <= 10000:
        raise ValueError('n must be between 0 and 10000')
    rng = random.Random(seed)
    result = {'flip': [], 'stable': []}
    seen = set()
    for _ in range(max(10000, n * 10000)):
        if all(len(v) == n for v in result.values()):
            break
        x = _candidate(rng)
        key = x[:3] + x[4:]
        if x[0] < x[1] or _partition(x) != 'pairs' or key in seen:
            continue
        other = x[:3] + (-x[3],) + x[4:]
        y, y2 = truth(x, world), truth(other, world)
        category = 'flip' if y[0] != y2[0] else 'stable'
        if len(result[category]) < n:
            seen.add(key)
            result[category].append(((x, y), (other, y2)))
    if any(len(v) != n for v in result.values()):
        raise RuntimeError('sampling limit reached')
    return result


def render(x, verb, alternate=False):
    """Render a tuple in one of two controlled German sentence forms."""
    if not isinstance(verb, str) or not re.fullmatch(r'[^\W\d_]+', verb, re.UNICODE):
        raise ValueError('verb must be a single word')
    source, gate, old, sign, size, boundary, goal = x
    if sign not in (-1, 1):
        raise ValueError('sign must be -1 or 1')
    if alternate:
        return (f'Das Ziel ist {goal}, die Grenze ist {boundary}, bei Quelle {source} und '
                f'Schwelle {gate} {verb} der Wert {old} um {size}.')
    return (f'Wenn Quelle {source} mindestens Schwelle {gate} erreicht, {verb} '
            f'der Wert {old} um {size}, die Grenze ist {boundary} und das Ziel ist {goal}.')


_NUMBER = r'(-?\d+)'
_WORD = r'([^\W\d_]+)'
_PRIMARY = re.compile(r'Wenn Quelle ' + _NUMBER + r' mindestens Schwelle ' + _NUMBER +
                      r' erreicht, ' + _WORD + r' der Wert ' + _NUMBER + r' um ' + _NUMBER +
                      r', die Grenze ist ' + _NUMBER + r' und das Ziel ist ' + _NUMBER + r'\.', re.UNICODE)
_ALT = re.compile(r'Das Ziel ist ' + _NUMBER + r', die Grenze ist ' + _NUMBER +
                  r', bei Quelle ' + _NUMBER + r' und Schwelle ' + _NUMBER + r' ' + _WORD +
                  r' der Wert ' + _NUMBER + r' um ' + _NUMBER + r'\.', re.UNICODE)


def parse(text, meanings):
    """Parse controlled text using a mapping of verbs to signs, or return None."""
    if not isinstance(text, str):
        return None
    match = _PRIMARY.fullmatch(text)
    if match:
        source, gate, verb, old, size, boundary, goal = match.groups()
    else:
        match = _ALT.fullmatch(text)
        if not match:
            return None
        goal, boundary, source, gate, verb, old, size = match.groups()
    sign = meanings.get(verb)
    if sign not in (-1, 1) or isinstance(sign, bool):
        return None
    return (int(source), int(gate), int(old), sign, int(size), int(boundary), int(goal))
