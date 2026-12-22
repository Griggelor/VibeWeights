"""Private, append-only development from anonymous signals and fresh measurements."""
import numpy as np
from .composition11aa import proposals, evaluate, bytes_used
from .growth11x import logistic
from .neural11q import Network
from .novel11z import fit
from .school10 import require


def zone(x, path):
    col = x[:, path['column']]
    keep = np.ones(len(x), bool)
    if path['low'] is not None:
        keep &= col >= path['low']
    if path['high'] is not None:
        keep &= col < path['high']
    return keep


def joint(p, mask):
    return np.column_stack((p, mask, p*mask, np.ones(len(p))))


def regions(x, p, y, two):
    """Scan all intervals of each new measurement against each existing route.

    A prefix sum of the change in hits under local reversal scores both
    orientations. Single-cut controls use the same search but restrict one end.
    """
    require(len(x) == len(p) == len(y) and len(y) >= 16 and np.isin(y, [0, 1]).all()
            and p.ndim == 2 and np.isfinite(x).all(), 'bad region training')
    sign = np.where((p >= .5) != y[:, None], 1, -1)
    best = None
    for col in range(7, x.shape[1]):
        order = np.argsort(x[:, col], kind='stable')
        z = x[order, col]
        prefix = np.vstack((np.zeros(p.shape[1], dtype=int), np.cumsum(sign[order], axis=0)))
        ends = np.r_[0, np.flatnonzero(np.diff(z) > 0)+1, len(y)]
        a, b = np.triu_indices(len(ends), 1)
        i, j = ends[a], ends[b]
        ok = (j-i >= 4) & (j-i <= len(y)-4)
        if not two:
            ok &= (i == 0) | (j == len(y))
        i, j = i[ok], j[ok]
        if not len(i):
            continue
        differences = prefix[j]-prefix[i]
        # Absolute fit to the target, rather than gain over a bad initial route.
        score = 2*differences-prefix[-1]
        k, source = np.unravel_index(abs(score).argmax(), score.shape)
        quality = int(abs(score[k, source]))
        if best is None or quality > best[0]:
            def cut(t):
                return None if t == 0 or t == len(z) else float((z[t-1]+z[t])/2)
            best = quality, dict(column=col, low=cut(i[k]), high=cut(j[k]), source=int(source),
                                 complement=bool(score[k, source] < 0))
    if best is None:
        return []
    spec = best[1]
    src = p[:, spec['source']]
    w = logistic(joint(src, zone(x, spec)), y)
    return [dict(kind='patch', **spec), dict(kind='feature', weights=w.tolist(), **spec)]


def apply(path, signals, inputs, initial_width):
    if path['kind'] not in ('patch', 'feature'):
        return evaluate(path, signals, inputs)
    idx = initial_width-2+path['source']
    require(initial_width-2 <= idx < signals.shape[1], 'unavailable earlier path')
    p = (signals[:, idx]+1)/2
    mask = zone(inputs, path)
    if path['kind'] == 'patch':
        return np.where(mask ^ path['complement'], 1-p, p)
    return Network._sigmoid(joint(p, mask) @ path['weights'])


def predict(initial, inputs, paths):
    s = initial
    for path in paths:
        s = np.column_stack((s, 2*apply(path, s, inputs, initial.shape[1])-1))
    return s, (s[:, initial.shape[1]-2:]+1)/2


def candidates(s, x, p, y, seed, two):
    options = proposals(s, x, y, seed, ('single', 'pair'))
    ids = np.random.default_rng(seed).permutation(s.shape[1])
    joined = np.column_stack((x, s[:, ids]))
    early = fit(joined, y, seed, True, 48)
    options.extend([dict(kind='short', ids=ids.tolist(), model=early),
                    dict(kind='long', ids=ids.tolist(), model=fit(joined, y, seed, True, 192, early)),
                    dict(kind='expert', ids=[], model=fit(x, y, seed, True, 192))])
    return options+regions(x, p, y, two)


def size(paths):
    basic = [v for v in paths if v['kind'] not in ('feature', 'patch')]
    return bytes_used(basic)+sum(8*(5+len(v.get('weights', ()))) for v in paths
                                 if v['kind'] in ('feature', 'patch'))


def dependencies(path, width):
    if 'source' in path:
        return [path['source']]
    return sorted(k-width+2 for k in path['ids'] if k >= width-2)
