"""An opt-in lexical projection. No donor, tokenizer or event labels at use time."""
from dataclasses import dataclass, replace
from hashlib import sha256
import json
from pathlib import Path
import re
from typing import TYPE_CHECKING

import numpy as np

from .attribute11ea import _CONNECTORS
from .reader11dm import _HAZARDS
from .select11eb import Selector
from .tensor11cn import parse_json


if TYPE_CHECKING:
    from .mutual11ef2 import Bank


def _vocab(words):
    return (type(words) is tuple and 0 < len(words) <= 256
            and all(type(w) is str and re.fullmatch('[a-z]{1,64}', w)
                    and w not in _HAZARDS and w not in _CONNECTORS
                    and not w.endswith('s') for w in words)
            and tuple(sorted(set(words))) == words)


@dataclass(frozen=True, slots=True)
class Lexicon:
    terms: tuple
    cues: tuple
    data: bytes

    def __post_init__(self):
        if (not _vocab(self.terms) or not _vocab(self.cues) or set(self.terms) & set(self.cues)
                or type(self.data) is not bytes or 128 in self.data
                or len(self.data) != len(self.terms)*len(self.cues)):
            raise ValueError('invalid lexical projection')

    @classmethod
    def from_vectors(cls, terms, cues, vectors):
        words = sorted(terms+cues)
        x = np.asarray(vectors)
        if x.dtype.kind not in 'iuf':
            raise ValueError('real numeric vectors required')
        x = x.astype(np.float64, copy=False)
        if (x.ndim != 2 or x.shape[0] != len(words) or not x.shape[1]
                or not np.isfinite(x).all()):
            raise ValueError('one finite vector per word required')
        x = x - x.mean(axis=0)
        norm = np.linalg.norm(x, axis=1, keepdims=True)
        if np.any(norm <= 1e-12) or not np.isfinite(norm).all():
            raise ValueError('degenerate vectors')
        x /= norm
        raw = x[[words.index(c) for c in cues]] @ x[[words.index(w) for w in terms]].T
        return cls(terms, cues, np.rint(127*np.clip(raw, -1, 1)).astype('i1').tobytes())

    def row(self, cue):
        i = self.cues.index(cue)*len(self.terms)
        return memoryview(self.data)[i:i+len(self.terms)].cast('b').toreadonly()

    def choose(self, cue, x, y):
        if cue not in self.cues or x == y or x not in self.terms or y not in self.terms:
            return None
        row = self.row(cue)
        a, b = row[self.terms.index(x)], row[self.terms.index(y)]
        if max(a, b) < 13 or abs(a-b) < 6:
            return None
        return x if a > b else y

    def pack(self):
        return json.dumps(dict(schema='vw-ef-1', terms=self.terms, cues=self.cues),
                          separators=(',', ':')).encode()+b'\n'+self.data

    @classmethod
    def load(cls, path, digest):
        with Path(path).open('rb') as f:
            raw = f.read(131073)
        if len(raw) > 131072 or sha256(raw).hexdigest() != digest:
            raise ValueError('unverified lexicon')
        header, _, data = raw.partition(b'\n')
        meta = parse_json(header)
        if (type(meta.get("terms")) is not list
                or type(meta.get("cues")) is not list):
            raise ValueError('invalid lexical header')
        lexicon = cls(tuple(meta['terms']), tuple(meta['cues']), data)
        if lexicon.pack() != raw:
            raise ValueError('noncanonical lexicon')
        return lexicon


def slots(words):
    if (len(words) != 14 or words[:4] != ('with', '#', 'as', 'the')
            or words[5:9] != ('and', '#', 'as', 'the')):
        return None
    if words[10:13] == ('#', '*', 'the'):
        return 13
    if words[10] == 'the' and words[12:] == ('*', '#'):
        return 11
    return None


@dataclass(frozen=True, slots=True)
class AliasHead:
    parent: Selector
    lexicon: 'Lexicon | Bank'

    def __post_init__(self):
        from .mutual11ef2 import Bank
        if type(self.parent) is not Selector or type(self.lexicon) not in (Lexicon, Bank):
            raise ValueError('invalid alias head')
        reserved = {w for a, b, _ in self.parent.expert.parent.families for w in (a, b)}
        if reserved.intersection(self.lexicon.terms+self.lexicon.cues):
            raise ValueError('reserved role marker')

    def infer(self, frame):
        if frame.blocked:
            return None, 'operator'
        words = frame.tokens
        q = slots(words)
        if (q is None or words[q] in (words[4], words[9])
                or any(w in words for a, b, _ in self.parent.expert.parent.families for w in (a, b))):
            return self.parent.infer(frame)
        resolved = self.lexicon.choose(words[q], words[4], words[9])
        if resolved is None:
            return None, 'unresolved'
        alternate = replace(frame, tokens=words[:q]+(resolved,)+words[q+1:])
        event, path = replace(self.parent.expert, strict=True).infer(alternate)
        if path != 'single':
            return None, 'unresolved'
        return event, 'alias'

    def predict(self, frame):
        return self.infer(frame)[0]
