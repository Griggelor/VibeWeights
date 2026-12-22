"""Experience-based admission and rolling retrieval without subject identifiers."""
from copy import deepcopy
from random import Random

import numpy as np

from .course11r import Model
from .school10 import require


class Archive:
    def __init__(self, mode='adaptive', capacity=8, margin=.002):
        require(mode in ('adaptive', 'fixed', 'random', 'all'), 'unrecognized policy')
        require(capacity is None or capacity > 0, 'bad capacity')
        self.mode, self.capacity, self.margin = mode, capacity, margin
        self.entries, self.credit, self.events = {}, {}, []
        self.evaluations = 0

    def consider(self, j, net, xy, seed):
        """Compare pre-update forecasts. Track marginal contributions on new data."""
        x, y = xy
        victim = None
        if self.mode == 'adaptive':
            losses = {k: float(((m.predict(x)-y)**2).mean()) for k, m in self.entries.items()}
            value = float(((net.predict(x)-y)**2).mean())
            self.evaluations += len(x)*(1+len(losses))
            best = min(losses.values(), default=1.)
            for k, v in losses.items():
                alternative = min([value]+[s for i, s in losses.items() if k != i])
                self.credit[k] = .98*self.credit[k]+max(0., alternative-v)
            if losses and best-value <= self.margin:
                return
            benefit = best-value if losses else 0.
        elif self.mode == 'fixed':
            if (j+1) % 20:
                return
            benefit = 0.
        elif self.mode == 'random':
            require(self.capacity is not None, 'missing reservoir size')
            if len(self.entries) == self.capacity:
                ticket = Random(f'{seed}/{j}/reservoir').randrange(j+1)
                if ticket >= self.capacity:
                    return
                victim = list(self.entries)[ticket]
            benefit = 0.
        else:
            benefit = 0.
        if len(self.entries) == self.capacity:
            if victim is None:
                victim = min(self.credit, key=self.credit.get)
            del self.credit[victim], self.entries[victim]
        child = deepcopy(net)
        # Inference-only snapshots store only learned parameters.
        child.m, child.v = {}, {}
        self.entries[j], self.credit[j] = child, benefit
        self.events.append([j, victim])

    def state(self):
        return dict(mode=self.mode, capacity=self.capacity, margin=self.margin,
                    events=self.events, evaluations=self.evaluations,
                    entries=[[k, self.credit[k], m.width, m.learn,
                              {name: v.tolist() for name, v in m.params.items()}]
                             for k, m in self.entries.items()])

    @classmethod
    def restore(cls, state):
        obj = cls(state['mode'], state['capacity'], state['margin'])
        obj.events, obj.evaluations = state['events'], state['evaluations']
        for k, score, width, learn, params in state['entries']:
            model = Model(0, learn, width)
            require(params.keys() == model.params.keys(), 'wrong parameter keys')
            for name, value in params.items():
                v = np.asarray(value, dtype=float)
                require(v.shape == model.params[name].shape and np.isfinite(v).all(), 'bad snapshot')
                model.params[name] = v
            model.m, model.v = {}, {}
            obj.entries[k], obj.credit[k] = model, score
        return obj


def retrieve(history, votes, previous, allowed, step, search=None):
    """Use only the last confirmed observations. Restrict inspected alternatives."""
    if not len(history):
        return previous, 0
    options = list(allowed)
    if search is not None:
        require(search > 0, 'invalid search size')
        others = [k for k in options if k != previous]
        offset = step % max(1, len(others))
        options = [previous]+(others[offset:]+others[:offset])[:search-1]
    require(previous in options, 'inaccessible current model')
    losses = [float(((votes[k]-history)**2).mean()) for k in options]
    return options[int(np.argmin(losses))], len(options)*len(history)
