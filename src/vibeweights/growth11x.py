"""Append-only private predictors. No task identifier or exam reaches this module."""
import numpy as np

from .neural11q import Network
from .school10 import require


def standardized(x, location, scale):
    return (x-location)/scale


def logistic(x, y):
    """Fit a regularized binary output on an existing representation."""
    weight = np.zeros(x.shape[1])
    for _ in range(8):
        p = Network._sigmoid(x @ weight)
        curvature = (x.T * (p*(1-p))) @ x + .5*np.eye(len(weight))
        weight += np.linalg.solve(curvature, x.T @ (y-p)-.5*weight)
    return weight


class Repertoire:
    def __init__(self, base, paths=()):
        self.base = base
        self.paths = list(paths)

    def inputs(self, x):
        a = np.asarray(x, dtype=float)
        h = self.base._forward(a)[1]
        return a, np.column_stack((h, np.ones(len(a)))), self.base.predict(a)

    @staticmethod
    def apply(path, features):
        x, h, votes = features
        kind = path['kind']
        if kind == 'practice':
            p = votes[:, path['parent']]
            return Network._sigmoid(path['weight'][0]*p+path['weight'][1])
        if kind == 'output':
            return Network._sigmoid(h @ path['weight'])
        z = standardized(x, path['center'], path['scale'])
        if kind == 'private':
            z = np.column_stack((z, h[:, :-1]))
        return path['net'].predict(z)[:, 0]

    def predict(self, x):
        a, h, votes = self.inputs(x)
        for path in self.paths:
            y = self.apply(path, (a, h, votes))
            votes = np.column_stack((votes, y))
        return votes

    def candidates(self, x, y, parent, seed, fixed=False, only=None):
        a, h, _ = self.inputs(x)
        p = self.predict(x)[:, parent]
        proposals = []
        if only == 'output':
            return [dict(kind='output', weight=logistic(h, y[:, 0]))]
        if not fixed and only is None:
            proposals.append(dict(kind='practice', parent=parent,
                                  weight=logistic(np.column_stack((p, np.ones(len(p)))), y[:, 0])))
            proposals.append(dict(kind='output', weight=logistic(h, y[:, 0])))
        center, scale = a.mean(axis=0), np.maximum(a.std(axis=0), 1.e-6)
        kinds = ('expert',) if fixed else ('private', 'expert')
        for kind in ((only,) if only else kinds):
            z = standardized(a, center, scale)
            if kind == 'private':
                z = np.column_stack((z, h[:, :-1]))
            net = Network(z.shape[1], 1, seed, width=16 if kind == 'private' else 32)
            rng = np.random.default_rng(seed)
            for _ in range(12):
                for ids in rng.permutation(len(z)).reshape(-1, 32):
                    net.train(z[ids], y[ids], np.zeros((len(ids), 1)), lr=.008)
            proposals.append(dict(kind=kind, center=center, scale=scale, net=net))
        return proposals

    def offer(self, x, candidates):
        features = self.inputs(x)
        incumbent = self.predict(x)
        features = (*features[:2], incumbent)
        return np.column_stack([incumbent]+[self.apply(p, features) for p in candidates])

    def admit(self, votes, y, candidates, fixed=False):
        n = votes.shape[1]-len(candidates)
        require(n == self.base.params['bc'].size + len(self.paths), 'candidate drift')
        losses = ((votes-y[:, None])**2).mean(axis=0)
        existing = int(np.argmin(losses[:n]))
        best = int(np.argmin(losses[n:]))
        if fixed or losses[n+best]+.005 < losses[existing]:
            self.paths.append(candidates[best])
            return n, candidates[best]['kind']
        return existing, 'reuse'

    def bytes(self):
        def count(path):
            params = path['net'].params if 'net' in path else {}
            return sum(a.nbytes for a in params.values()) + sum(
                a.nbytes for a in path.values() if isinstance(a, np.ndarray))
        return sum(count(p) for p in self.paths)

    def state(self):
        return [{k: (v.state() if k == 'net' else v.tolist() if isinstance(v, np.ndarray) else v)
                 for k, v in p.items()} for p in self.paths]

    @classmethod
    def restore(cls, base, paths):
        restored = []
        for i, p in enumerate(paths):
            require(p['kind'] in ('practice', 'output', 'private', 'expert'), 'unknown path')
            if p['kind'] == 'practice':
                require(0 <= p['parent'] < base.params['bc'].size+i, 'forward dependency')
            restored.append({k: (Network.restore(v) if k == 'net' else
                                np.asarray(v) if isinstance(v, list) else v) for k, v in p.items()})
        return cls(base, restored)
