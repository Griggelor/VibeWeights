"""Estimate candidate risk from similar confirmed contexts without task IDs."""
import numpy as np
from .school10 import require
from .routing11z import Scorer, describe


class Memory:
    def __init__(self, seed, state=None):
        self.router = Scorer(seed, state['router'] if state else None)
        self.records = state['records'] if state else []
        self.offset = np.asarray(state['offset'] if state else [0., 0.], float)
        require(np.isfinite(self.offset).all() and all(len(r['cue']) == 8 and
                len(r['loss']) == len(r['features']) <= len(self.offset)
                for r in self.records), 'invalid memory')

    def state(self):
        return dict(router=self.router.state(), records=self.records, offset=self.offset.tolist())

    def adjust(self, p):
        require(p.shape[1] >= len(self.offset), 'paths removed')
        self.offset = np.pad(self.offset, (0, p.shape[1]-len(self.offset)))
        return np.clip(p+self.offset, 0., 1.)

    def recall(self, cue, n):
        """Laplace kernel over shared questions. New candidates have no prior."""
        require(len(cue) == 8 and np.isin(cue, [0, 1]).all(), 'wrong cue')
        if not self.records:
            return np.zeros(n), np.zeros(n)
        distances = np.count_nonzero(np.array([r['cue'] for r in self.records]) != cue, axis=1)
        weight = np.exp(-2.*distances)
        cost, mass = np.zeros(n), np.zeros(n)
        for w, record in zip(weight, self.records):
            loss = record['loss']
            cost[:len(loss)] += w*np.asarray(loss)
            mass[:len(loss)] += w
        return cost/np.maximum(mass, 1.e-12), mass

    def choose(self, p, y, kind):
        d = describe(p, y)
        if kind == 'neural':
            return self.router.score(d)
        if kind == 'brier':
            return d[:, 0]
        require(kind in ('memory', 'hybrid'), 'unknown rule')
        risk, mass = self.recall(y[:8], len(d))
        estimate = self.router.score(d) if kind == 'hybrid' else d[:, 0]
        blend = .7*mass/(1.+mass)
        return estimate + blend*(risk-estimate)

    def confirm(self, p, y, follow, answers, index):
        d = describe(p, y)
        loss = ((follow >= .5) != answers[:, None]).mean(axis=0)
        self.router.teach(d, loss)
        best = int(loss.argmin())
        self.records.append(dict(features=d.tolist(), cue=y[:8].tolist(), loss=loss.tolist(),
                                 best=best, chosen=index, gradient=float((follow[:, best]-answers).mean())))

    def practice(self, index, target):
        r = self.records[index]
        if target == 'choice':
            self.router.teach(np.asarray(r['features']), r['loss'])
        else:
            require(target == 'apply', 'unknown practice')
            k = r['best']
            self.offset[k] = np.clip(self.offset[k]-.12*r['gradient'], -.2, .2)


def challenge(p, costs):
    """Seek four points separating the current favorite and credible rivals."""
    best = int(np.argmin(costs))
    priority = (abs(p-p[:, best:best+1])*np.exp(-8*(costs-costs[best]))).max(axis=1)
    return np.argsort(-priority.round(12), kind='stable')[:4].tolist()
