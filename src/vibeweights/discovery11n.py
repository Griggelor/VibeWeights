"""Budgeted, prospective discovery of numerical programs.

Input names are opaque. Archived programs remain eligible as building blocks,
independently of whether they ever beat the supplied baseline.
"""
from copy import deepcopy
from math import isfinite

from .discovery11m import combine, fit


class Search:
    def __init__(self, mode='deep', budget=48):
        if mode not in ('flat', 'deep'):
            raise ValueError('mode must be flat or deep')
        if not isinstance(budget, int) or isinstance(budget, bool) or budget < 0:
            raise ValueError('budget must be a nonnegative integer')
        self.mode = mode
        self.budget = budget
        self.rules = []
        self.examples = []
        self.features = []
        self.selected = None
        self.steps = 0
        self.searched = 0
        self.nested = 0
        self.reused = 0
        self.underperforming_reused = 0
        self.seed = 2463534242

    def _random(self, n):
        self.seed = (1664525 * self.seed + 1013904223) & 0xffffffff
        return (self.seed >> 8) % n

    def _values(self, x):
        vals = []
        for rule in self.rules:
            op, a, b = rule['expr']
            av = vals[a] if isinstance(a, int) else x.get(a, 0.0)
            bv = vals[b] if isinstance(b, int) else x.get(b, 0.0)
            vals.append(None if av is None or bv is None else combine(op, av, bv))
        return vals

    @staticmethod
    def _answer(v, rule):
        return int(v <= rule['cut']) ^ (1 - rule['left'])

    def predict(self, x, neural: float) -> float:
        if self.selected is None:
            return neural
        values = self._values(x)
        v = values[self.selected]
        return neural if v is None else self._answer(v, self.rules[self.selected])

    def observe(self, x, y: int, neural: float):
        if (not isinstance(x, dict) or any(not isinstance(k, str) or
                not isinstance(v, (int, float)) or not isfinite(v) for k, v in x.items())
                or y not in (0, 1) or not isfinite(neural)):
            raise ValueError('expected finite numerical features, binary label and finite baseline')
        if not isinstance(self.budget, int) or isinstance(self.budget, bool) or self.budget < 0:
            raise ValueError('budget must be a nonnegative integer')
        values = self._values(x)
        best, selected = 0.0, None
        # Bound squared-loss arithmetic for every finite float baseline.
        baseline = max(-1e150, min(1e150, neural))
        for i, (rule, value) in enumerate(zip(self.rules, values)):
            if value is None:
                continue
            rule['age'] += 1
            gain = (baseline-y)**2 - (self._answer(value, rule)-y)**2
            rule['gain'] += (gain - rule['gain']) / rule['age']
            margin = rule['gain']
            if rule['age'] >= 16 and margin > best:
                best, selected = margin, i
        self.selected = selected
        self.steps += 1
        self.features = sorted(set(self.features).union(x))
        self.examples.append([dict(x), y])
        if len(self.examples) > 32:
            self.examples.pop(0)
        if self.steps % 32 == 0 and self.features:
            self._propose()

    def _propose(self):
        rows = [self._values(x) for x, _ in self.examples]
        labels = [y for _, y in self.examples]
        raw = self.features
        # All prior rules are reachable, including rules with negative prospective gain.
        inputs = raw + list(range(len(self.rules))) if self.mode == 'deep' else raw
        columns = {k: [x.get(k, 0.0) for x, _ in self.examples] for k in raw}
        columns.update({i: [row[i] for row in rows] for i in range(len(self.rules))})
        best = None
        for _ in range(self.budget):
            a = inputs[self._random(len(inputs))]
            b = inputs[self._random(len(inputs))]
            op = ('add', 'sub', 'mul', 'distance', 'magnitude')[self._random(5)]
            nested = isinstance(a, int) or isinstance(b, int)
            self.searched += 1
            if nested:
                self.nested += 1
            col = [None if u is None or v is None else combine(op, u, v)
                   for u, v in zip(columns[a], columns[b])]
            if None in col:
                continue
            bound = fit(col, labels)
            if bound is None:
                continue
            if best is None or bound[0] < best[0]:
                best = (bound[0], op, a, b, bound[1], bound[2])
        if best is not None:
            _, op, a, b, cut, left = best
            if any(isinstance(v, int) and self.rules[v]['age'] > 0 and
                   self.rules[v]['gain'] <= 0 for v in (a, b)):
                self.underperforming_reused += 1
            self.rules.append({'expr': [op, a, b], 'cut': cut, 'left': left,
                               'age': 0, 'gain': 0.0})
            if isinstance(a, int) or isinstance(b, int):
                self.reused += 1

    def stats(self):
        return {'searched': self.searched, 'created': len(self.rules),
                'nested': self.nested, 'reused': self.reused,
                'active': int(self.selected is not None),
                'underperforming': sum(r['age'] > 0 and r['gain'] <= 0 for r in self.rules),
                'underperforming_reused': self.underperforming_reused}

    def state(self):
        return deepcopy({'mode': self.mode, 'budget': self.budget, 'rules': self.rules,
                         'examples': self.examples, 'features': self.features,
                         'selected': self.selected, 'steps': self.steps,
                         'searched': self.searched, 'nested': self.nested,
                         'reused': self.reused, 'underperforming_reused': self.underperforming_reused,
                         'seed': self.seed})

    @classmethod
    def restore(cls, state):
        s = deepcopy(state)
        obj = cls(s['mode'], s['budget'])
        for key in ('rules', 'examples', 'features', 'selected', 'steps', 'searched',
                    'nested', 'reused', 'underperforming_reused', 'seed'):
            setattr(obj, key, s[key])
        return obj
