"""Anonymous order-sensitive question contrasts for the social impulse.

Only unlabelled text reaches fit(). Slots have no semantic role or direction.
The output contains neither participants nor expected answers.
"""
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
import json

from .induction06l import tokens
from .lesson_weights import canonical
from .phrasing06 import name


def contrast(left, right):
    a, b = tokens(left), tokens(right)
    if len(a) != len(b) or a[-1] != "?" or b[-1] != "?":
        raise ValueError("Two comparable questions required")
    changed = [i for i, t in enumerate(a) if t != b[i]]
    if len(changed) != 2:
        raise ValueError("Two variable positions required")
    values = [name(seq[i]) for seq in (a, b) for i in changed]
    if len(set(values)) != 4 or any(seq.count(seq[i]) != 1 for seq in (a, b) for i in changed):
        raise ValueError("Distinct fillers required")
    return tuple("*" if i in changed else word for i, word in enumerate(a))


def bind(pattern, words):
    if len(words) != len(pattern):
        return None
    values = []
    for expected, observed in zip(pattern, words, strict=True):
        if expected == "*":
            try:
                values.append(name(observed))
            except ValueError:
                return None
        elif expected != observed:
            return None
    return tuple(values) if len(set(values)) == 2 else None


@dataclass(frozen=True)
class Sensor:
    patterns: tuple

    def __post_init__(self):
        if not 1 <= len(self.patterns) <= 63 or tuple(sorted(set(self.patterns))) != self.patterns:
            raise ValueError("Invalid contrast bank")
        for p in self.patterns:
            fixed = tuple(t for t in p if t != "*")
            if (not 5 <= len(p) <= 48 or p.count("*") != 2 or p[-1] != "?"
                    or sum(t.isalpha() for t in fixed) < 2 or tokens(" ".join(fixed)) != fixed):
                raise ValueError("Invalid contrast")

    @classmethod
    def fit(cls, texts):
        rows = tuple(texts)
        if not 2 <= len(rows) <= 128:
            raise ValueError("Bounded question inventory required")
        found = set()
        for a, b in combinations(rows, 2):
            try:
                found.add(contrast(a, b))
            except ValueError:
                continue
        return cls(tuple(sorted(found)))

    @property
    def width(self):
        return len(self.patterns) + 1

    def impulse(self, question):
        try:
            words = tokens(question)
        except ValueError:
            words = ()
        matching = [i for i, p in enumerate(self.patterns) if bind(p, words)]
        # Unknown or competing shapes use a reserved, untrained coordinate.
        x = [0.] * self.width
        x[matching[0] if len(matching) == 1 else -1] = 1.
        return x

    def dumps(self):
        return canonical(["question-contrast-06n-1", self.patterns])

    @property
    def identity(self):
        return sha256(self.dumps()).hexdigest()

    @classmethod
    def loads(cls, raw):
        if type(raw) is not bytes or len(raw) > 200_000:
            raise ValueError("Bad sensor size")
        try:
            result = cls(tuple(tuple(p) for p in json.loads(raw)[1]))
            if result.dumps() != raw:
                raise ValueError
            return result
        except (ValueError, KeyError, TypeError, RecursionError, IndexError, AttributeError) as exc:
            raise ValueError("Invalid sensor") from exc
