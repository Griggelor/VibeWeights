"""Independent held-out, actual distinguishing contrasts for PT11U."""
import random

import tasks11r as r
import tasks11s as s
from tasks11t import panel as boundary_panel


def reverse_pairs(seed, n=64):
    rng = random.Random(seed)
    result, seen = [], set()
    for _ in range(max(10000, n * 30000)):
        if len(result) == n:
            return result
        a = r._sample(rng)
        size = rng.randint(1, 8)
        b = a[:4] + (size,) + a[5:]
        if a == b or a in seen or b in seen or r.partition(a) != 'boundary' or r.partition(b) != 'boundary':
            continue
        ya, yb = s.truth(a, 'reverse'), s.truth(b, 'reverse')
        if ya[0] != yb[0] and s.truth(a, 'classic') == s.truth(b, 'classic'):
            result.append(((a, ya), (b, yb)))
            seen.update((a, b))
    raise RuntimeError('reverse exam sampling limit')


def panels(seed, world, meanings, n=64):
    if world in ('floor', 'mirror'):
        out = {k: boundary_panel(seed, world, k, n, meanings) for k in
               ('separate', 'positive', 'negative')}
        pairs = out['separate']
    elif world == 'reverse':
        pairs = reverse_pairs(seed, n)
        out = {'separate': pairs}
        for name, shift in (('positive', 31), ('negative', -31)):
            out[name] = [[(r._translated(x, shift), s.truth(r._translated(x, shift), world))
                          for x, _ in pair] for pair in pairs]
    else:
        raise ValueError('unknown world')
    verbs = {sign: sorted(v for v, val in meanings.items() if val == sign)[0]
             for sign in (-1, 1)}
    out['wording'] = []
    for pair in pairs:
        parsed = []
        for x, y in pair:
            text = s.render2(x, verbs[x[3]])
            value = s.parse(text, meanings)
            if value != x or s.parse(s.render2(x, 'unbelegt'), meanings) is not None:
                raise RuntimeError('bad wording')
            parsed.append((value, y))
        out['wording'].append(parsed)
    return out
