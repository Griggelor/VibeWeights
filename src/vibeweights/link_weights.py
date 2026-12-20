"""PT05. Learn a scoped two-hop operation from examples with exact agreement.

An ordinary query uses the selector and the two selected fact banks. It never
consults an example bank. Teaching or withdrawing can change the selector, so
rebuild that small projection from the current, confirmed state on every edit.
"""
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json

from .lesson_de import Lesson
from .lesson_weights import CODES, WIDTH, Expert, _dot, canonical
from .link_de import _checked_name

PATHS = {
    "journey": tuple(product(("sign", "color"), ("standard", "express"))),
    "care": tuple(product(("food", "toy"), ("morning", "evening"))),
}
KINDS = ("sign", "color", "standard", "express", "food", "toy", "morning",
         "evening", "journey", "care")
DOMAIN = {k: d for d, paths in PATHS.items() for pair in paths for k in (*pair, d)}
FORMAT = "pt05-agreement-1"
LIMIT = 1_500_000


@dataclass(frozen=True)
class Selector:
    worlds: tuple
    weights: tuple

    def scores(self, world):
        if world not in self.worlds:
            return (0,) * 6
        x = CODES[self.worlds.index(world)]
        return tuple(_dot(row, x) // WIDTH for row in self.weights)

    def options(self, world, domain):
        n, incomplete, *votes = self.scores(world)
        if not n or incomplete:
            return ()
        return tuple(p for p, count in zip(PATHS[domain], votes, strict=True) if count == n)


def _valid(value):
    return type(value) is str and _checked_name(value) == value


def _check(q):
    if (not isinstance(q, Lesson) or q.kind not in KINDS or not _valid(q.world)
            or not _valid(q.key)):
        raise ValueError("Ungültige Adresse.")


def _project(banks, domain):
    examples = banks[KINDS.index(domain)]
    worlds = tuple(sorted({key[0] for key in examples.keys}))
    rows = [[0] * WIDTH for _ in range(6)]
    for world, _, name in examples.keys:
        target = examples._read((world, "sign", name))
        ends = [_follow(banks, world, name, path)[1] for path in PATHS[domain]]
        # Missing candidates do not provide negative supervision.
        complete = None not in ends
        flags = [True, not complete, *(complete and y == target for y in ends)]
        x = CODES[worlds.index(world)]
        for row, flag in zip(rows, flags, strict=True):
            if flag:
                for i, v in enumerate(x):
                    row[i] += v
    return Selector(worlds, tuple(map(tuple, rows)))


def _read(banks, world, kind, key):
    # The outer bank index selects the relation. PT04's inner relation slot
    # stays constant, so no PT04 composed query can leak into this path.
    return banks[KINDS.index(kind)]._read((world, "sign", key))


def _follow(banks, world, key, path):
    first, second = path
    mid = _read(banks, world, first, key)
    return mid, _read(banks, world, second, mid) if mid is not None else None


@dataclass(frozen=True)
class Links:
    banks: tuple = (Expert(),) * len(KINDS)

    def __post_init__(self):
        # Derived state is never accepted from an unverified external file.
        object.__setattr__(self, "selectors", tuple(_project(self.banks, d) for d in PATHS))

    def selector(self, domain):
        return self.selectors[tuple(PATHS).index(domain)]

    def current(self, q):
        _check(q)
        return _read(self.banks, q.world, q.kind, q.key)

    def trace(self, q):
        _check(q)
        if q.action != "ask" or q.value is not None:
            raise ValueError("Frage erwartet.")
        if q.kind not in PATHS:
            return None, None, self.current(q)
        paths = self.selector(q.kind).options(q.world, q.kind)
        if len(paths) != 1:
            return None, None, None
        return paths[0], *_follow(self.banks, q.world, q.key, paths[0])

    def answer(self, q):
        return self.trace(q)[2]

    def revise(self, q):
        _check(q)
        action = "example" if q.kind in PATHS else "teach"
        if q.action == "withdraw":
            if q.value is not None:
                raise ValueError("Widerruf ohne neuen Wert erwartet.")
        elif q.action != action or not _valid(q.value):
            raise ValueError("Ungültiger Unterricht.")
        cells = list(self.banks)
        i = KINDS.index(q.kind)
        item = Lesson("withdraw" if q.action == "withdraw" else "teach",
                      q.world, "sign", q.key, q.value)
        cells[i] = cells[i].revise(item)
        return Links(tuple(cells))

    def dumps(self):
        banks = {k: json.loads(b.dumps()) for k, b in zip(KINDS, self.banks, strict=True)}
        selectors = {d: dict(worlds=s.worlds, weights=s.weights)
                     for d, s in zip(PATHS, self.selectors, strict=True)}
        body = dict(format=FORMAT, banks=banks, selectors=selectors)
        return canonical(dict(model=body, sha256=sha256(canonical(body)).hexdigest())) + b"\n"

    @classmethod
    def loads(cls, raw):
        if type(raw) is not bytes or len(raw) > LIMIT:
            raise ValueError("Ungültige Größe des Lernstands.")
        try:
            body = json.loads(raw)["model"]
            banks = tuple(Expert.loads(canonical(body["banks"][k]) + b"\n") for k in KINDS)
            for bank in banks:
                if not all(_valid(w) and kind == "sign" and _valid(k) for w, kind, k in bank.keys):
                    raise ValueError
                if not all(map(_valid, bank.labels)):
                    raise ValueError
            # Verify all derived weights independently of the stored checksum.
            obj = cls(banks)
            if raw != obj.dumps():
                raise ValueError
            return obj
        except (ValueError, KeyError, TypeError, IndexError, RecursionError, OverflowError) as exc:
            raise ValueError("Lernstand beschädigt oder falsche Version.") from exc
