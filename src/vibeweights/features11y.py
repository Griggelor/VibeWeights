"""Private proposal search. No law, exam answer or future lesson enters this module."""
import numpy as np
from .growth11x import Repertoire, logistic
from .neural11q import Network
from .school10 import require


def collisions(hidden, x, count, random=None):
    """Match disjoint examples in hidden space despite separated raw inputs."""
    x = np.asarray(x, dtype=float)
    require(0 < 2*count <= len(x) == len(hidden), 'pair budget')
    i, j = np.triu_indices(len(x), 1)
    raw = np.linalg.norm((x[i]-x[j])/np.maximum(x.std(axis=0), 1.e-6), axis=1)
    near = np.max(np.abs(hidden[i]-hidden[j]), axis=1) < 1.e-9
    eligible = np.flatnonzero(raw > 1.)
    order = (eligible[np.lexsort((eligible, -raw[eligible].round(9), ~near[eligible]))]
             if random is None else random.permutation(eligible))
    used, idx = set(), []
    for k in order:
        if i[k] not in used and j[k] not in used:
            idx.extend((int(i[k]), int(j[k])))
            used.update(idx[-2:])
            if len(idx) == count*2:
                break
    require(len(idx) == 2*count, 'insufficient separated pairs')
    return idx


def joint(p, pair):
    a, b = p[:, pair].T
    return np.column_stack((a, b, a*b, np.ones(len(a))))


class Library(Repertoire):
    """Immutable original paths and append-only extensions, including learned combinations."""
    @staticmethod
    def apply(path, features):
        x, h, votes = features
        if path['kind'] == 'combine':
            return Network._sigmoid(joint(votes, path['pair']) @ path['weight'])
        if path['kind'] == 'bridge':
            return Network._sigmoid(np.column_stack((h, (x-path['center'])/path['scale'])) @ path['weight'])
        return Repertoire.apply(path, features)

    def proposals(self, x, y, seed, mode, conflict):
        require(mode in ('ladder', 'output', 'expert', 'combine', 'all'), 'growth mode')
        def one(kind):
            return self.candidates(x, y, 0, seed, only=kind)[0]
        if mode == 'expert':
            return [one('expert')]
        out = one('output')
        if mode == 'output':
            return [out]
        a, h, _ = self.inputs(x)
        target = y[:, 0]
        error = np.mean((Network._sigmoid(h @ out['weight'])-target)**2)
        if mode == 'ladder' and not conflict and error < .055:
            return [out]
        p = self.predict(a)
        # Complement the strongest channel with the one most related to its residual.
        first = int(np.argmin(np.mean((p-target[:, None])**2, axis=0)))
        affinity = np.abs((p-p.mean(axis=0)).T @ (target-p[:, first]))
        affinity[first] = -1
        pair = np.array([first, int(np.argmax(affinity))])
        mix = dict(kind='combine', pair=pair, weight=logistic(joint(p, pair), target))
        if mode == 'combine':
            return [mix]
        center, scale = a.mean(axis=0), np.maximum(a.std(axis=0), 1.e-6)
        w = logistic(np.column_stack((h, (a-center)/scale)), target)
        bridge = dict(kind='bridge', weight=w, center=center, scale=scale)
        return [out, mix, bridge, one('private'), one('expert')]

    @classmethod
    def restore(cls, base, paths):
        restored = []
        for i, path in enumerate(paths):
            kind = path['kind']
            if kind in ('combine', 'bridge'):
                if kind == 'combine':
                    pair = path['pair']
                    require(len(pair) == 2 and len(set(pair)) == 2 and
                            all(type(j) is int and 0 <= j < 2+i for j in pair), 'invalid combination')
                restored.append({k: np.asarray(v) if isinstance(v, list) else v for k, v in path.items()})
            else:
                require(kind in ('output', 'private', 'expert'), 'unavailable type')
                restored.extend(Repertoire.restore(base, [path]).paths)
        return cls(base, restored)
