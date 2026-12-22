"""Selective confirmation learned from paid observations and shadow routing.

Each confirmation starts a shadow that uses the unverified report instead.
Later paid labels score both routers; no other labels enter the learner.
"""
from vibeweights.advice11r import Router as Base


class Router:
    def __init__(self, n, cost=.04, budget=128):
        self.base = Base(n, 'never', cost)
        self.cost, self.budget = cost, budget
        self.queries = self.steps = 0
        self.shadows = []
        self.value = 0.0
        self.samples = 0

    def pick(self):
        return self.base.pick()

    def ask(self, votes, report):
        # Exploration supplies feedback even before the first estimate.
        f = self.base._features(self.base._forecasts(votes), report)
        return self.queries < self.budget and (self.steps % 16 == 0 or
               (self.samples >= 4 and self.value * (0.5 + f[3]) > self.cost))

    def observe(self, votes, report, truth=None):
        # Compare actual and no-query routing only on subsequently paid labels.
        if truth is not None:
            actual = tuple(truth)
            for s in self.shadows:
                a = tuple(int(p >= .5) for p in votes[self.base.pick()]) == actual
                b = tuple(int(p >= .5) for p in votes[s['router'].pick()]) == actual
                s['gain'] += int(a) - int(b)
                s['observed'] += 1
            shadow = Base.restore(self.base.state())
            shadow.observe(votes, report)
            self.shadows.append(dict(router=shadow, age=0, gain=0, observed=0))
            self.queries += 1
        self.base.observe(votes, report, truth)
        keep = []
        for s in self.shadows:
            if s['age']:
                s['router'].observe(votes, report, truth)
            s['age'] += 1
            if s['age'] >= 25:
                if s['observed']:
                    # Estimate 24-decision impact from the paid subsample.
                    target = 24 * s['gain'] / s['observed']
                    self.samples += 1
                    self.value += (target - self.value) / self.samples
            else:
                keep.append(s)
        self.shadows = keep
        self.steps += 1

    def state(self):
        return dict(base=self.base.state(), cost=self.cost, budget=self.budget,
                    queries=self.queries, steps=self.steps, value=self.value,
                    samples=self.samples, shadows=[dict(router=s['router'].state(),
                    age=s['age'], gain=s['gain'], observed=s['observed']) for s in self.shadows])

    @classmethod
    def restore(cls, state):
        obj = cls(state['base']['n'], state['cost'], state['budget'])
        obj.base = Base.restore(state['base'])
        obj.queries, obj.steps = state['queries'], state['steps']
        obj.value, obj.samples = state['value'], state['samples']
        obj.shadows = [dict(router=Base.restore(s['router']), age=s['age'],
                            gain=s['gain'], observed=s['observed']) for s in state['shadows']]
        return obj
