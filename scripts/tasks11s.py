"""Held-out worlds, transformations, and German sentence forms."""
import random
import re

if __package__:
    from . import tasks11r
else:
    import tasks11r

WORLDS = frozenset(('reverse', 'floor', 'cap', 'bounce', 'anchor', 'double', 'mirror'))
KINDS = frozenset(('conflict', 'common', 'positive', 'negative', 'scale', 'boundary'))
partition = tasks11r.partition


def truth(x, w):
    if w not in WORLDS and w != 'classic':
        raise ValueError('unknown world')
    if w not in ('double', 'mirror'):
        return tasks11r.truth(x, w)
    source, gate, old, sign, size, boundary, goal = x
    if sign not in (-1, 1):
        raise ValueError('invalid sign')
    active = source >= gate
    final = old
    if active:
        step = old + sign * size
        final = old + 2 * sign * size if w == 'double' else boundary - abs(step - boundary)
    return int(final >= goal), int(active)


def panel(seed, w, kind, n=64):
    """Return deterministic, balanced pairs in a held-out invariant partition.

    Conflict/common compare the outcome against classic at both endpoints.
    Boundary panels have n//2 flips, with the remainder non-flips.
    Common and transformation panels balance first-endpoint labels within one.
    """
    if w not in WORLDS or kind not in KINDS:
        raise ValueError('unknown world or kind')
    if kind in ('conflict', 'common') and w == 'anchor':
        raise ValueError('anchor is not translation invariant')
    if kind == 'boundary' and w not in ('cap', 'bounce', 'floor', 'mirror'):
        raise ValueError('boundary panels require a boundary-sensitive world')
    if not isinstance(n, int) or isinstance(n, bool) or not 0 <= n <= 10000:
        raise ValueError('n must be an integer from 0 to 10000')
    rng = random.Random(seed)
    target = 'boundary' if kind == 'boundary' else 'scale' if kind == 'scale' else 'shift'
    # Some worlds permit disagreement in only one outcome direction.
    if kind == 'boundary':
        quotas = {False: n - n // 2, True: n // 2}
    elif kind == 'conflict':
        quotas = {True: n}
    else:
        groups = [(0, 0), (0, 1), (1, 0), (1, 1)]
        rng.shuffle(groups)
        quotas = {v: n // 4 + (i < n % 4) for i, v in enumerate(groups)}
    result, seen = [], set()
    for _ in range(max(10000, n * 10000)):
        if len(result) == n:
            break
        x = tasks11r._sample(rng)
        if x in seen or partition(x) != target:
            continue
        if kind == 'boundary':
            x2 = x[:5] + (x[5] + 8,) + x[6:]
        elif kind == 'scale':
            x2 = tuple(v if i == 3 else 2 * v for i, v in enumerate(x))
        else:
            x2 = tasks11r._translated(x, -31 if kind == 'negative' else 31)
        y, y2 = truth(x, w), truth(x2, w)
        if kind in ('conflict', 'common'):
            want = kind == 'conflict'
            if (y[0] != truth(x, 'classic')[0]) != want or (y2[0] != truth(x2, 'classic')[0]) != want:
                continue
        group = (y[0] != y2[0]) if kind == 'boundary' else True if kind == 'conflict' else y
        if quotas[group]:
            quotas[group] -= 1
            seen.add(x)
            result.append(((x, y), (x2, y2)))
    if len(result) != n:
        raise RuntimeError('sampling limit reached')
    return result


def _validate(x, verb):
    if not isinstance(verb, str) or not re.fullmatch(r'[^\W\d_]+', verb, re.UNICODE):
        raise ValueError('verb must be a single word')
    if x[3] not in (-1, 1):
        raise ValueError('invalid sign')


def render0(x, verb):
    _validate(x, verb)
    s, g, o, _, z, b, t = x
    return f'Ab Quelle {s} bei Schwelle {g} {verb} der Betrag {o} um {z}, Grenze {b}, Ziel {t}.'


def render1(x, verb):
    _validate(x, verb)
    s, g, o, _, z, b, t = x
    return f'Ziel {t}, Grenze {b}, der Betrag {o} {verb} um {z} bei Quelle {s} und Schwelle {g}.'


def render2(x, verb):
    _validate(x, verb)
    s, g, o, _, z, b, t = x
    return f'Bei Schwelle {g} und Quelle {s} gilt für Betrag {o}, {verb} um {z}, Ziel {t}, Grenze {b}.'


_N = r'(-?\d+)'
_V = r'([^\W\d_]+)'
_PATTERNS = (
    re.compile(r'Ab Quelle ' + _N + r' bei Schwelle ' + _N + r' ' + _V + r' der Betrag ' + _N + r' um ' + _N + r', Grenze ' + _N + r', Ziel ' + _N + r'\.'),
    re.compile(r'Ziel ' + _N + r', Grenze ' + _N + r', der Betrag ' + _N + r' ' + _V + r' um ' + _N + r' bei Quelle ' + _N + r' und Schwelle ' + _N + r'\.'),
    re.compile(r'Bei Schwelle ' + _N + r' und Quelle ' + _N + r' gilt für Betrag ' + _N + r', ' + _V + r' um ' + _N + r', Ziel ' + _N + r', Grenze ' + _N + r'\.'),
)


def parse(text, meanings):
    if not isinstance(text, str):
        return None
    for i, pattern in enumerate(_PATTERNS):
        match = pattern.fullmatch(text)
        if not match:
            continue
        a = match.groups()
        if i == 0:
            s, g, verb, o, z, b, t = a
        elif i == 1:
            t, b, o, verb, z, s, g = a
        else:
            g, s, o, verb, z, t, b = a
        sign = meanings.get(verb)
        if sign not in (-1, 1) or isinstance(sign, bool):
            return None
        return int(s), int(g), int(o), sign, int(z), int(b), int(t)
    return None
