"""Mask identities, learn whether to consult a frozen reference reader, and abstain on conflict."""
from collections import Counter
from dataclasses import dataclass, replace
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path

import numpy as np

from .attribute11ea import Open, _CONNECTORS
from .tensor11cn import parse_json
from .triad11du import Frame


# Generic introducing words, applied only after the original operator check.
_INTRO = frozenset('wearing dressed playing cast'.split())
_FUNCTION = _CONNECTORS | _INTRO | frozenset('person someone whom during behind outside under'.split())


def masked(frame):
    counts = Counter(frame.tokens)
    return tuple(t if t in _FUNCTION or t in ('#', '*') else
                 '=' if counts[t] > 1 else '_' for t in frame.tokens)


def features(frame):
    """Only structure, function words and within-report equality survive."""
    words = masked(frame)
    pivot = words.index('*')
    x = {'bias': 1., 'count '+str(min(words.count('='), 4)): 1.,
         'names '+str(words[:pivot].count('#')): .6}
    for size in (1, 2, 3):
        for i in range(len(words)-size+1):
            segment = words[i:i+size]
            x['seq '+' '.join(segment)] = 1. if '*' in segment else .55
    for side, part in [('L', words[:pivot][::-1]), ('R', words[pivot+1:])]:
        marks = [t for t in part if t in ('#', '=')]
        x[side+' closest '+(marks[0] if marks else 'empty')] = 1.35
        x[side+' shape '+''.join(marks[:3])] = .8
        for i, t in enumerate(part[:3]):
            x[side+' '+str(i)+' '+t] = .7/(i+1)
    return x


@dataclass(frozen=True, slots=True)
class Gate:
    weights: tuple

    def __post_init__(self):
        if type(self.weights) is not tuple or not self.weights:
            raise ValueError('empty gate')
        last = ''
        for row in self.weights:
            if (type(row) is not tuple or len(row) != 2 or type(row[0]) is not str
                    or not last < row[0] or len(row[0]) > 128 or type(row[1]) is not float
                    or not isfinite(row[1]) or abs(row[1]) > 1e4):
                raise ValueError('invalid gate weights')
            last = row[0]

    @classmethod
    def fit(cls, examples):
        data = tuple(examples)
        if (any(type(frame) is not Frame or type(value) is not bool for frame, value in data)
                or len({v for _, v in data}) != 2
                or len({f.tokens for f, _ in data}) != len(data)):
            raise ValueError('two classes and distinct masked reports required')
        samples = [features(frame) for frame, _ in data]
        keys = sorted(set().union(*samples))
        x = np.array([[s.get(k, 0.) for k in keys] for s in samples])
        y = np.array([1. if v else -1. for _, v in data])
        w = x.T @ np.linalg.solve(x@x.T+2*np.eye(len(data)), y)
        return cls(tuple((k, round(float(a), 10)) for k, a in zip(keys, w, strict=True)))

    def score(self, frame):
        row = features(frame)
        return sum(row.get(k, 0.)*v for k, v in self.weights)

    def pack(self):
        return json.dumps(dict(schema='vw-eb-1', weights=self.weights),
                          separators=(',', ':'), allow_nan=False).encode()

    @classmethod
    def load(cls, path, digest):
        with Path(path).open('rb') as f:
            raw = f.read((1 << 20)+1)
        if len(raw) > (1 << 20) or sha256(raw).hexdigest() != digest:
            raise ValueError('unverified gate')
        obj = parse_json(raw)
        if (type(obj) is not dict or type(obj.get('weights')) is not list
                or not all(type(r) is list for r in obj['weights'])):
            raise ValueError('invalid gate')
        gate = cls(tuple(map(tuple, obj['weights'])))
        if gate.pack() != raw:
            raise ValueError('noncanonical gate')
        return gate


@dataclass(frozen=True, slots=True)
class Selector:
    expert: Open
    gate: Gate
    mode: str = 'learned'
    phrases: bool = False
    places: bool = False
    extended_places: bool = False

    def __post_init__(self):
        if type(self.extended_places) is not bool or (self.extended_places and not self.places):
            raise ValueError('extended place grammar requires places')
        if (type(self.places) is not bool or type(self.phrases) is not bool or type(self.expert) is not Open or not self.expert.parallel or self.expert.strict
                or type(self.gate) is not Gate or self.mode not in ('learned', 'always', 'reverse')):
            raise ValueError('invalid selector or expert')

    def infer(self, frame):
        if frame.blocked:
            return None, 'operator'
        base = self.expert.parent
        known = any(t in frame.tokens for a, b, _ in base.families for t in (a, b))
        if self.places:
            from .place11ei2 import resolve
            handled, prepared = resolve(frame, extended=self.extended_places)
            if handled:
                if prepared is None or known:
                    return None, 'place_conflict'
                event, path = replace(self.expert, strict=True).infer(prepared)
                return (event, 'place') if path == 'single' else (None, 'place_unresolved')
        if known:
            return base.predict(frame), 'known'
        if '=' not in masked(frame):
            return base.predict(frame), 'unique'
        score = (1. if self.mode == 'always' else
                 self.gate.score(frame)*(-1 if self.mode == 'reverse' else 1))
        if score < -.15:
            return base.predict(frame), 'direct'
        # Keep the original text for the fallback. Only normalize descriptions.
        words = tuple('as' if t in _INTRO else t for t in frame.tokens)
        normalized = replace(frame, tokens=words)
        proposal, route = self.expert.infer(normalized)
        if route == 'base':
            if self.phrases and score > .15:
                from .phrases11eb2 import refine
                shorter = refine(frame)
                if shorter is not None:
                    retried, path = self.expert.infer(shorter)
                    if path in ('single', 'double'):
                        return retried, 'refined_'+path
            return base.predict(frame), 'missing'
        if route == 'ambiguous':
            proposal, alt = replace(self.expert, strict=True).infer(normalized)
            if alt not in ('single', 'double'):
                return None, 'ambiguous'
            route = alt
        if score <= .15:
            return ((proposal, 'agree') if proposal == base.predict(frame)
                    else (None, 'undecided'))
        return proposal, route

    def predict(self, frame):
        return self.infer(frame)[0]
