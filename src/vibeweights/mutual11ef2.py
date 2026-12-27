"""Distil reciprocal preferences without retaining vectors or a dense score table."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

from .alias11ef import Lexicon, _vocab
from .tensor11cn import parse_json


def _best(row):
    best = max(row)
    if best < 13 or sum(best-v < 6 for v in row) != 1:
        return None
    return row.index(best)


@dataclass(frozen=True, slots=True)
class Links:
    terms: tuple
    cues: tuple
    pairs: tuple

    def __post_init__(self):
        if (not _vocab(self.terms) or not _vocab(self.cues) or set(self.terms) & set(self.cues)
                or type(self.pairs) is not tuple or len(self.pairs) > min(len(self.cues), len(self.terms))
                or any(type(p) is not tuple or len(p) != 2 or type(p[0]) is not int
                       or type(p[1]) is not int or not 0 <= p[0] < len(self.cues)
                       or not 0 <= p[1] < len(self.terms) for p in self.pairs)
                or self.pairs != tuple(sorted(self.pairs))
                or any(len({p[i] for p in self.pairs}) != len(self.pairs) for i in [0, 1])):
            raise ValueError('invalid reciprocal links')

    @classmethod
    def distil(cls, table):
        if type(table) is not Lexicon:
            raise ValueError('expected dense lexicon')
        rows = [list(table.row(c)) for c in table.cues]
        back = [_best(col) for col in zip(*rows, strict=True)]
        pairs = tuple((i, j) for i, row in enumerate(rows)
                      if (j := _best(row)) is not None and back[j] == i)
        return cls(table.terms, table.cues, pairs)

    def common(self, other):
        if type(other) is not Links or self.terms != other.terms or self.cues != other.cues:
            raise ValueError('different vocabulary')
        return Links(self.terms, self.cues, tuple(p for p in self.pairs if p in other.pairs))

    def choose(self, cue, x, y):
        if cue not in self.cues or x == y or x not in self.terms or y not in self.terms:
            return None
        i = self.cues.index(cue)
        for source, target in self.pairs:
            if source == i and self.terms[target] in (x, y):
                return self.terms[target]
        return None

    def pack(self):
        return json.dumps(dict(schema='vw-ef2-1', terms=self.terms, cues=self.cues, pairs=self.pairs),
                          separators=(',', ':')).encode()

    @classmethod
    def load(cls, path, digest):
        with Path(path).open('rb') as f:
            raw = f.read(65537)
        if len(raw) > 65536 or sha256(raw).hexdigest() != digest:
            raise ValueError('unverified links')
        meta = parse_json(raw)
        if (any(type(meta.get(k)) is not list for k in ('terms', 'cues', 'pairs'))
                or any(type(row) is not list for row in meta['pairs'])):
            raise ValueError('invalid links')
        result = cls(tuple(meta['terms']), tuple(meta['cues']), tuple(map(tuple, meta['pairs'])))
        if result.pack() != raw:
            raise ValueError('noncanonical links')
        return result


@dataclass(frozen=True, slots=True)
class Bank:
    units: tuple

    def __post_init__(self):
        if (type(self.units) is not tuple or not self.units
                or any(type(u) is not Links for u in self.units)):
            raise ValueError('expected link units')
        names = self.terms+self.cues
        if len(set(names)) != len(names):
            raise ValueError('overlapping vocabulary')

    @property
    def terms(self):
        return tuple(w for u in self.units for w in u.terms)

    @property
    def cues(self):
        return tuple(w for u in self.units for w in u.cues)

    def choose(self, cue, x, y):
        for unit in self.units:
            if cue in unit.cues:
                return unit.choose(cue, x, y)
        return None
