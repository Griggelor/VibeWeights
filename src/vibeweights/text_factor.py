"""A local two-label text specialist with one scalar embedding per recurring term."""
from collections import Counter
from dataclasses import dataclass
from math import exp, isfinite
from random import Random
import re


def terms(text):
    return set(re.findall(r"[^\W\d_]+", text.casefold()))


@dataclass
class TextFactor:
    labels: list
    weights: dict

    @classmethod
    def initialize(cls, pairs, seed):
        labels = sorted({y for _, y in pairs})
        if len(labels) != 2 or "Unknown" in labels:
            raise ValueError("two classes required")
        frequency = Counter(w for text, _ in pairs for w in terms(text))
        rng = Random(seed)
        vocab = sorted(w for w, n in frequency.items() if 1 < n < len(pairs))
        return cls(labels, {w: rng.uniform(-0.1, 0.1) for w in vocab})

    def active(self, text):
        return sorted(terms(text) & self.weights.keys())

    def predict(self, text):
        keys = self.active(text)
        if len(keys) != 2:
            return "Unknown"
        x, y = keys
        v = self.weights[x] * self.weights[y]
        return self.labels[int(v > 0)] if abs(v) >= 1.0 else "Unknown"

    def update(self, pairs, steps, *, only=None):
        if not pairs or type(steps) is not int or steps <= 0:
            raise ValueError("empty update")
        rows = []
        for text, label in pairs:
            active = self.active(text)
            if len(active) != 2 or label not in self.labels or (only is not None and only not in active):
                raise ValueError("ambiguous training input")
            rows.append((*active, 1 if label == self.labels[1] else -1))
        w = self.weights.copy()
        for _ in range(steps):
            gradient = dict.fromkeys(w, 0.0)
            for x, y, target in rows:
                margin = target*w[x]*w[y]
                p = exp(-abs(margin))
                g = -target * (p if margin >= 0 else 1.0)/(1.0 + p)
                gradient[x] += g*w[y]
                gradient[y] += g*w[x]
            for token in ([only] if only else w):
                w[token] -= 0.5 * gradient[token] / len(rows)
        if not all(isfinite(x) for x in w.values()):
            raise ValueError("nonfinite state")
        self.weights = w

    def withdraw(self, word):
        if word not in self.weights:
            raise ValueError("unknown token")
        self.weights[word] = 0.0


def infer_roles(expert, practice):
    """Two-color co-occurrences without knowing either side's semantic name."""
    graph = {token: set() for token in expert.weights}
    for text, _ in practice:
        pair = expert.active(text)
        if len(pair) != 2:
            raise ValueError("two recurring terms required")
        x, y = pair
        graph[x].add(y)
        graph[y].add(x)
    roles = {}
    if not graph:
        raise ValueError("empty graph")
    pending = [(min(graph), 0)]
    while pending:
        token, side = pending.pop()
        if token in roles:
            if roles[token] != side:
                raise ValueError("inconsistent term roles")
            continue
        roles[token] = side
        pending.extend((v, 1-side) for v in sorted(graph[token]))
    if set(roles) != set(graph):
        raise ValueError("disconnected term roles")
    return roles


def guarded(expert, roles, text):
    """Optional conservative host policy for a positive single proposition."""
    keys = expert.active(text)
    if len(keys) != 2 or {roles.get(k) for k in keys} != {0, 1}:
        return "Unknown"
    if terms(text).intersection({"nicht", "kein", "keine", "keinen", "keinem", "keiner",
                                 "keines", "ohne", "weder", "noch", "oder"}):
        return "Unknown"
    return expert.predict(text)
