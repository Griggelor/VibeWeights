"""Example-derived compositional reader and equal-slot trained control."""
import numpy as np

ROOTS = ('foto', 'bild', 'film', 'szene', 'gemeinsam', 'beide',
         'mindestens', 'irgendeine', 'anders', 'ungleich')
NEG = 'umgekehrt'
PAIRS = ((0, 0), (0, 1), (1, 0), (1, 1))


def lesson():
    tables = ((0, 0, 1, 1), (0, 1, 0, 1), (0, 0, 0, 1),
              (0, 1, 1, 1), (0, 1, 1, 0))
    rows = []
    for i, word in enumerate(ROOTS):
        for k, (a, b) in enumerate(PAIRS):
            rows.append((word, a, b, tables[i // 2][k]))
            if i < 4:
                rows.append((NEG + ' ' + word, a, b, 1 - tables[i // 2][k]))
    return rows


def vector(phrase, a, b):
    tokens = phrase.split()
    v = np.zeros(43)
    for i, word in enumerate(ROOTS):
        if word in tokens:
            v[4*i + 2*a+b] = 1
    v[40] = int(NEG in tokens)
    v[41] = int(NEG in tokens) * a
    v[42] = int(NEG in tokens) * b
    return v


class Composed:
    """Select word tables and an operator from training examples only."""
    def fit(self, examples):
        self.tables = {}
        for word in ROOTS:
            values = {(a, b): y for phrase, a, b, y in examples if phrase == word}
            if set(values) != set(PAIRS):
                raise ValueError('incomplete lesson')
            self.tables[word] = tuple(values[p] for p in PAIRS)
        # Candidate operators are selected by empirical error on negative lessons.
        candidates = (lambda x: x, lambda x: 1-x, lambda x: 0, lambda x: 1)
        neg = [(phrase, a, b, y) for phrase, a, b, y in examples if NEG in phrase.split()]
        if not neg:
            raise ValueError('missing operator lesson')
        errors = [sum(fn(self.tables[p.split()[-1]][2*a+b]) != y
                      for p, a, b, y in neg) for fn in candidates]
        self.operator_scores = tuple(errors)
        self._operators = candidates
        return self

    def interpret(self, phrase):
        words = phrase.split()
        found = [self.tables[w] for w in words if w in self.tables]
        if not found or any(t != found[0] for t in found):
            return None
        table = found[0]
        if NEG in words:
            table = tuple(self._operators[int(np.argmin(self.operator_scores))](x) for x in table)
        return table


class Neural:
    """Freely trained 43-input sigmoid neuron, 44 scalar parameters."""
    def fit(self, rows, seed):
        rng = np.random.default_rng(seed)
        x = np.array([np.r_[vector(p, a, b), 1.] for p, a, b, _ in rows])
        y = np.array([r[3] for r in rows])
        self.weights = rng.normal(0, .01, 44)
        for _ in range(1200):
            z = np.clip(x @ self.weights, -30, 30)
            self.weights -= .6 * (x.T @ (1 / (1 + np.exp(-z)) - y) / len(y))
        return self

    def interpret(self, phrase):
        if not any(w in phrase.split() for w in ROOTS):
            return None
        return tuple(int(np.r_[vector(phrase, a, b), 1.] @ self.weights >= 0)
                     for a, b in PAIRS)


class Nonlinear:
    """44 learned scalars. Two tanh units with a linear input skip."""
    @staticmethod
    def inputs(p, a, b):
        return [float(w in p.split()) for w in (*ROOTS,NEG)]+[a,b]

    def fit(self, examples, seed):
        rng = np.random.default_rng(seed)
        x = np.array([self.inputs(p,a,b) for p,a,b,_ in examples])
        y = np.array([v for *_,v in examples])
        self.w = rng.normal(0,.3,(14,2))
        self.v = rng.normal(0,.3,16)
        xb = np.c_[x,np.ones(len(x))]
        for _ in range(1600):
            h = np.tanh(xb@self.w)
            z = np.column_stack((xb,h))
            err = (1/(1+np.exp(-np.clip(z@self.v,-30,30)))-y)/len(x)
            self.w -= .45*(xb.T@((err[:,None]*self.v[-2:])*(1-h*h)))
            self.v -= .45*(z.T@err)
        return self

    def interpret(self, phrase):
        if not any(w in phrase.split() for w in ROOTS):
            return None
        x = np.array([self.inputs(phrase,a,b)+[1.] for a,b in PAIRS])
        return tuple(map(int,np.column_stack((x,np.tanh(x@self.w)))@self.v >= 0))
