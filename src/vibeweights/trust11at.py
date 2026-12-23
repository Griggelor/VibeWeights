"""Private memories. All features available before an optional observation."""
import numpy as np
from .experience11as import Head


class Memory:
    def __init__(self, weights):
        self.head = Head(weights)
        self.age = np.zeros(8, int)
        self.surprise = np.zeros(8)
        self.recent = {}
        self.switches = 0
        self.experiences = []

    def advance(self):
        self.age += 1
        self.surprise *= .75
        self.recent = {i: v for i, v in self.recent.items() if self.age[i] <= 3}

    def observe(self, row, answer, archive=None):
        old = int(self.head.w[row].argmax())
        self.experiences.append([int(row), int(answer)])
        self.recent[row] = answer
        self.surprise[row] = float(old != answer)
        self.age[row] = 0
        if archive is not None and old != answer and len(self.recent) >= 3:
            # Switch only if one archived hypothesis explains every recent observation.
            rows = list(self.recent)
            match = np.all(archive[:, rows].argmax(-1) == list(self.recent.values()), axis=1)
            if match.sum() == 1:
                self.head = Head(archive[match][0])
                self.switches += 1
        self.head.observe(row, answer)

    def features(self, archive):
        pred = self.head.w.argmax(-1)
        dup = (pred.reshape(2, 4, 1) == pred.reshape(2, 1, 4)).sum(-1).ravel() > 1
        # Disagreement of plausible earlier specialists, with no simulator IDs.
        ids = list(self.recent)
        maps = archive.argmax(-1)
        mismatch = (maps[:, ids] != list(self.recent.values())).sum(1)
        weights = np.exp(-2.*mismatch)
        doubt = ((maps != pred)*weights[:, None]).sum(0)/weights.sum()
        age = self.age/(self.age+4.)
        same = np.repeat(self.surprise.reshape(2, 4).max(1), 4)
        one = np.ones(8)
        news = one*self.surprise.max()
        return np.column_stack((one, age, dup, doubt, same, news, age*dup,
                                age*same, age*news, age*doubt, self.surprise, age**2))

    def save(self):
        return dict(head=self.head.save(), age=self.age.tolist(), surprise=self.surprise.tolist(),
                    recent=list(self.recent.items()), switches=self.switches, log=self.experiences)

    @classmethod
    def load(cls, d):
        obj = cls(d['head'])
        obj.age, obj.surprise = np.array(d['age']), np.array(d['surprise'])
        obj.recent, obj.switches = dict(d['recent']), d['switches']
        obj.experiences = [list(v) for v in d['log']]
        return obj


class Risk:
    def __init__(self):
        self.xx = np.eye(12)
        self.xy = np.zeros(12)

    def update(self, x, wrong):
        self.xx += np.outer(x, x)
        self.xy += x*float(wrong)

    def weights(self):
        return np.linalg.solve(self.xx, self.xy)

    def save(self):
        return dict(xx=self.xx.tolist(), xy=self.xy.tolist())

    @classmethod
    def load(cls, d):
        result = cls()
        result.xx, result.xy = np.array(d['xx']), np.array(d['xy'])
        return result


def choose(features, available, rule, beta, random_values, prior):
    z = features
    if rule == 'learned':
        value = z@beta
    elif rule == 'age':
        value = z[:, 1]
    elif rule == 'conflict':
        value = z[:, 2]+.5*z[:, 1]
    elif rule == 'uncertainty':
        value = z[:, 3]
    elif rule == 'random':
        value = random_values
    elif rule == 'prior':
        age = np.minimum(1., (4./12)*z[:, 1]/(1.-z[:, 1]))
        value = prior[0]+age*prior[4]+age**2*prior[5]+prior[6]
    else:
        raise ValueError(rule)
    # Identical random tie breaker for all policies.
    return int(np.lexsort((random_values, np.where(available, value, -np.inf)))[-1])


def execute(tables, route, start):
    x = start
    for op in route:
        x = tables[op, x]
    return int(x)


def probes(routes):
    """Reuse prefix experiments and join them at shared operation boundaries."""
    pieces = {tuple(p[:j]) for p in routes for j in range(1, len(p)+1)}
    return sorted(pieces | {a+b[1:] for a in pieces for b in pieces if a[-1] == b[0]},
                  key=lambda p: (len(p), p))


def experiment(options, start, actions, tasks):
    """Prefer a short distinguishing action. Skip if no requested answer changes."""
    def separates(path, x):
        return execute(options[0], path, x) != execute(options[1], path, x)
    if not any(separates(path, x) for path, x in tasks):
        return None
    return next((p for p in actions if separates(p, start)), None)
