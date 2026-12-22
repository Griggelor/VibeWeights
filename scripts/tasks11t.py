"""Held-out distinguishing contrasts for the floor and mirror worlds."""
import random

if __package__:
    from . import tasks11r, tasks11s
else:
    import tasks11r
    import tasks11s

WORLDS = frozenset(('floor', 'mirror'))
KINDS = frozenset(('separate', 'positive', 'negative', 'ordinary', 'wording'))
partition = tasks11r.partition


def truth(x, w):
    if w not in WORLDS:
        raise ValueError('unknown world')
    return tasks11s.truth(x, w)


def _check(w, n):
    if w not in WORLDS:
        raise ValueError('unknown world')
    if not isinstance(n, int) or isinstance(n, bool) or not 0 <= n <= 10000:
        raise ValueError('n must be an integer from 0 to 10000')


def guided(seed, w, split, n=64):
    """Construct unlabeled boundary contrasts in the train or boundary partition.

    Both endpoints have the same non-boundary values. The formulas select
    boundaries that flip the target while keeping the competing rules fixed.
    No world labels are consulted during construction.
    """
    _check(w, n)
    if split not in ('train', 'boundary'):
        raise ValueError('unknown split')
    rng = random.Random(seed)
    result, seen = [], set()
    if n == 0:
        return result
    for _ in range(max(10000, 5000 * n)):
        x = tasks11r._sample(rng)
        source, gate, old, sign, size, _, goal = x
        if source < gate or partition(x) != split:
            continue
        v = old + sign * size
        if w == 'floor':
            # Classic is false and bounce true at both endpoints.
            if v > goal - 2 or not 3 < goal <= 25:
                continue
            lo = max(3, (v + goal + 1) // 2)
            if lo >= goal:
                continue
            bounds = [rng.randint(lo, goal - 1), rng.randint(goal, 25)]
        else:
            # Classic and cap are true at both endpoints; mirror crosses goal.
            if v <= goal or goal < 3:
                continue
            midpoint = (v + goal + 1) // 2
            if midpoint > 25 or midpoint <= goal:
                continue
            bounds = [rng.randint(goal, midpoint - 1), rng.randint(midpoint, 25)]
        rng.shuffle(bounds)
        a, b = (x[:5] + (bound, goal) for bound in bounds)
        if a in seen or b in seen:
            continue
        seen.update((a, b))
        result.append((a, b))
        if len(result) == n:
            return result
    raise RuntimeError('sampling limit reached')


def panel(seed, w, kind, n=64, meanings=None):
    """Return labeled endpoint pairs in held-out invariant partitions.

    The three contrast panels share the same seeded boundary bases; the
    translated panels shift both endpoints by +31 or -31. Ordinary and
    wording use the held-out probe partition. Wording checks the third German
    form and rejection of an unknown verb before returning numeric inputs.
    """
    _check(w, n)
    if kind not in KINDS:
        raise ValueError('unknown kind')
    if kind in ('separate', 'positive', 'negative'):
        pairs = guided(seed, w, 'boundary', n)
        delta = {'separate': 0, 'positive': 31, 'negative': -31}[kind]
        if delta:
            pairs = [(tasks11r._translated(a, delta), tasks11r._translated(b, delta))
                     for a, b in pairs]
    else:
        pairs = [(a[0], b[0]) for a, b in tasks11r.pairs(seed, w, 'probe', n)] if w == 'floor' else [
            (a[0], b[0]) for a, b in tasks11r.pairs(seed, 'classic', 'probe', n)]
        if kind == 'wording':
            if meanings is None:
                meanings = {'steigt': 1, 'sinkt': -1}
            verbs = {s: sorted(v for v, sign in meanings.items() if sign == s)[0]
                     for s in (-1, 1)}

            def read(x):
                parsed = tasks11s.parse(tasks11s.render2(x, verbs[x[3]]), meanings)
                if (parsed != x or
                        tasks11s.parse(tasks11s.render2(x, 'unbelegt'), meanings) is not None):
                    raise RuntimeError('wording round-trip failed')
                return parsed
            pairs = [(read(a), read(b)) for a, b in pairs]
    return [((a, truth(a, w)), (b, truth(b, w))) for a, b in pairs]
