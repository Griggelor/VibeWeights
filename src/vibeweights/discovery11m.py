"""Private construction and prospective selection of numerical predicates.

Feature names are opaque. An expression can refer to any earlier computation.
The experiment allocates one proposal per 32 examples, with no lifetime quota.
"""
from collections import Counter
from itertools import combinations
from math import isfinite
from operator import add, mul, sub

from .school10 import require

OPS = {"add": add, "sub": sub, "mul": mul, "distance": lambda x, y: abs(x-y),
       "magnitude": lambda x, y: abs(x+y)}


def fit(values, labels):
    # A decision boundary must separate values, never two rows with equal values.
    rows = sorted(zip(values, labels, strict=True))
    positives = sum(labels)
    n = len(rows)
    best = None
    left = 0
    for i, (v, y) in enumerate(rows[:-1], 1):
        left += y
        if rows[i][0] == v:
            continue
        right = positives-left
        errors = left + n-i-right
        loss = min(errors, n-errors)
        if best is None or loss < best[0]:
            best = (loss, v, int(errors > n-errors))
    return best


def combine(op, a, b):
    # Discard numerically undefined constructions, preserving older methods.
    z = OPS[op](a, b)
    return z if isfinite(z) else None


class Discovery:
    def __init__(self, compose, *, depth=None):
        require(depth in (None, "deep", "flat"), "invalid search")
        self.depth = depth
        self.compose = compose
        self.examples = []
        self.rules = []
        self.selected = None
        self.counts = Counter()
        self.searched = 0

    def state(self):
        state = dict(compose=self.compose, examples=self.examples, rules=self.rules,
                    selected=self.selected, counts=dict(self.counts), searched=self.searched)

        if self.depth:
            state["depth"] = self.depth
        return state

    def expand(self, x):
        out = dict(x)
        for i, rule in enumerate(self.rules):
            op, a, b = rule["expr"]
            value = out.get(a, 0.)
            if op != "raw":
                value = combine(op, value, out.get(b, 0.))
            # Decline the entire derived route for an unrepresentable result.
            if value is None:
                return None
            out[i] = value
        return out

    def offer(self, values, i):
        rule = self.rules[i]
        return int(values[i] <= rule["cut"]) ^ (1-rule["left"])

    def predict(self, x, neural):
        values = self.expand(x)
        return neural if self.selected is None or values is None else self.offer(values, self.selected)

    def observe(self, x, y, neural):
        require(all(type(k) is str and isfinite(v) for k, v in x.items()), "bad discovery inputs")
        values = self.expand(x)
        require(values is not None, "unstable composition")
        chosen = self.selected
        self.counts["neural" if chosen is None else str(chosen)] += 1
        score, self.selected = 0., None
        for i, rule in enumerate(self.rules):
            rule["age"] += 1
            rule["gain"] += (neural-y)**2 - (self.offer(values, i)-y)**2
            # Every comparison uses the base predictor on the same future cases.
            margin = rule["gain"]/rule["age"]
            if rule["age"] >= 16 and margin > score:
                score, self.selected = margin, i
        self.examples.append((dict(x), y))
        if len(self.examples) % 32 == 0:
            self.propose()

    def propose(self):
        rows = [self.expand(x) for x, _ in self.examples]
        labels = [y for _, y in self.examples]
        raw = sorted({k for row in rows for k in row if type(k) is str})
        # Integer references address earlier expressions, never user-supplied strings.
        columns = {k: [r.get(k, 0.) for r in rows] for k in [*raw, *range(len(self.rules))]}
        entered = {tuple(r["expr"]) for r in self.rules}
        best = None

        def candidates():
            for a in raw:
                yield ("raw", a, None), columns[a]
            if self.compose:
                inputs = raw if self.depth == "flat" else columns
                if self.depth:
                    for a in inputs:
                        yield ("mul", a, a), [combine("mul", u, u) for u in columns[a]]
                for a, b in combinations(inputs, 2):
                    for op in (("add", "sub", "mul") if self.depth else OPS):
                        yield (op, a, b), [combine(op, u, v) for u, v in zip(columns[a], columns[b])]

        for expr, column in candidates():
            if expr in entered or None in column:
                continue
            self.searched += 1
            bound = fit(column, labels)
            if bound and (best is None or bound[0] < best[0]):
                best = (bound[0], expr, bound[1], bound[2])
        if best:
            _, expr, cut, left = best
            self.rules.append(dict(expr=expr, cut=cut, left=left, gain=0., age=0))
