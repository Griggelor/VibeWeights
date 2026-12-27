"""An opt-in directed event head for one predicate and three declared people."""
from dataclasses import dataclass
from hashlib import sha256
from itertools import permutations
import json
from math import isfinite
from pathlib import Path
import re
from typing import TYPE_CHECKING

import numpy as np

from .assurance11do import Guarded
from .reader11dm import _HAZARDS
from .tensor11cn import parse_json


if TYPE_CHECKING:
    from .intake11ec import Intake
    from .observe11ee import ObservationGate


ORDERS = tuple(permutations(range(3)))
_LIMIT = 4 << 20


def _name(value):
    return type(value) is str and re.fullmatch('[A-Z][a-z]{0,63}', value)


@dataclass(frozen=True, slots=True)
class Frame:
    people: tuple
    verb: str
    tokens: tuple

    def __post_init__(self):
        if (type(self.people) is not tuple or len(self.people) != 3
                or not all(map(_name, self.people)) or len(set(self.people)) != 3
                or type(self.verb) is not str or not re.fullmatch('[a-z]{1,63}s', self.verb)
                or self.verb in ('is', 'as') or type(self.tokens) is not tuple
                or self.tokens.count('#') != 3 or self.tokens.count('*') != 1
                or not all(type(w) is str and (w in ('#', '*') or re.fullmatch('[a-z]{1,64}', w))
                           for w in self.tokens)):
            raise ValueError('invalid three-person frame')

    @property
    def blocked(self):
        return self.verb in _HAZARDS or any(w in _HAZARDS for w in self.tokens)

    def event(self, order):
        return self.people[order[0]], self.verb, self.people[order[1]]


def parse(text, names):
    if (type(names) is not tuple or len(names) != 3 or not all(map(_name, names))
            or len(set(names)) != 3 or type(text) is not str
            or not re.fullmatch('[A-Za-z]{1,64}( [A-Za-z]{1,64})*', text)):
        raise ValueError('expected an ASCII report and three distinct names')
    people, verbs, tokens = [], [], []
    for i, word in enumerate(text.split()):
        if word in names:
            people.append(word)
            tokens.append('#')
        elif word.islower() and word.endswith('s') and word not in ('is', 'as'):
            verbs.append(word)
            tokens.append('*')
        elif i and not word.islower():
            raise ValueError('unidentified name')
        else:
            tokens.append(word.lower())
    if len(verbs) != 1:
        raise ValueError('expected a single predicate')
    return Frame(tuple(people), verbs[0], tuple(tokens))


def rows(frame, context=True):
    """Emit the same three rows for any consistent relabelling of people and action."""
    words = ('^', '^')+frame.tokens+('$', '$')
    verb = words.index('*')
    positions = [i for i, w in enumerate(words) if w == '#']
    result = []
    for rank, i in enumerate(positions):
        side = 'before' if i < verb else 'after'
        span = words[min(i, verb)+1:max(i, verb)]
        others = span.count('#')
        gap = min(len(span), 4)
        x = {'index '+str(rank): .7, side: 1., 'near '+side: 1.5/(1+len(span)),
             f'between {side} {others}': 1., f'gap {side} {gap}': .6,
             f'order {rank} {sum(j < verb for j in positions)}': .8}
        if context:
            left, right = words[i-1], words[i+1]
            x.update({'left '+left: 1.3, 'right '+right: 1.3,
                      'left2 '+words[i-2]+' '+left: .85,
                      'right2 '+right+' '+words[i+2]: .85,
                      'around '+left+' '+right: .6,
                      f'{side} left {left}': .7, f'{side} right {right}': .7})
            for token in span:
                x['inside '+token] = .45
        result.append(x)
    return result


def design(frames, context=True):
    samples = [row for frame in frames for row in rows(frame, context)]
    keys = sorted(set().union(*(s.keys() for s in samples)))
    if not keys:
        raise ValueError('empty training set')
    index = {k: i for i, k in enumerate(keys)}
    x = np.zeros((len(samples), len(keys)))
    for i, sample in enumerate(samples):
        for key, value in sample.items():
            x[i, index[key]] = value
    shaped = x.reshape(-1, 3, len(keys))
    return keys, shaped-shaped.mean(axis=1, keepdims=True)


def target(frame, actor, recipient):
    if actor == recipient or actor not in frame.people or recipient not in frame.people:
        raise ValueError('unknown or duplicate participant')
    return np.array([0 if n == actor else 1 if n == recipient else 2 for n in frame.people])


def rank(scores):
    ordered = np.asarray(scores)
    if ordered.shape != (3, 3) or not np.isfinite(ordered).all():
        raise ValueError('invalid scores')
    values = sorted(((sum(float(ordered[i, j]) for j, i in enumerate(order)), order)
                     for order in ORDERS), reverse=True)
    return values[0][1], values[0][0]-values[1][0]


@dataclass(frozen=True, slots=True)
class Head:
    weights: tuple
    margin: float
    context: bool

    def __post_init__(self):
        if (type(self.context) is not bool or type(self.margin) is not float
                or not 0 <= self.margin <= 10 or type(self.weights) is not tuple or not self.weights):
            raise ValueError('bad threshold, representation or parameters')
        last = ''
        for item in self.weights:
            if (type(item) is not tuple or len(item) != 4 or type(item[0]) is not str
                    or not last < item[0] or len(item[0]) > 200
                    or any(type(w) is not float or not isfinite(w) or abs(w) > 1e6 for w in item[1:])):
                raise ValueError('bad row')
            last = item[0]

    @classmethod
    def fit(cls, examples, *, context=True, margin=.35):
        data = tuple(examples)
        keys, x = design([e[0] for e in data], context)
        y = np.eye(3)[np.concatenate([target(*e) for e in data])]-1/3
        x = x.reshape(len(y), -1)
        w = x.T @ np.linalg.solve(x@x.T+np.eye(len(y))*2., y)
        return cls(tuple((k, *(round(float(a), 10) for a in v))
                         for k, v in zip(keys, w, strict=True)), float(margin), context)

    def scores(self, frame):
        samples = rows(frame, self.context)
        result = np.zeros((3, 3))
        for key, a, b, c in self.weights:
            for i, sample in enumerate(samples):
                if key in sample:
                    v = sample[key]
                    result[i, 0] += v*a
                    result[i, 1] += v*b
                    result[i, 2] += v*c
        return result-result.mean(axis=0)

    def predict(self, frame):
        if frame.blocked:
            return None
        order, gap = rank(self.scores(frame))
        return frame.event(order) if gap > max(self.margin, 1e-8) else None

    def pack(self):
        raw = json.dumps(dict(schema='vw-du-1', context=self.context, margin=self.margin,
                              weights=self.weights), separators=(',', ':'), allow_nan=False).encode()
        if len(raw) > _LIMIT:
            raise ValueError('oversized head')
        return raw

    @classmethod
    def load(cls, path, digest):
        with Path(path).open('rb') as f:
            raw = f.read(_LIMIT+1)
        if len(raw) > _LIMIT or sha256(raw).hexdigest() != digest:
            raise ValueError('unverified head')
        data = parse_json(raw)
        if (type(data) is not dict or type(data.get('weights')) is not list
                or not all(type(r) is list for r in data['weights'])):
            raise ValueError('invalid rows')
        model = cls(tuple(map(tuple, data['weights'])), data.get('margin'), data.get('context'))
        if model.pack() != raw:
            raise ValueError('noncanonical head')
        return model


@dataclass(frozen=True, slots=True)
class Bound:
    parent: Guarded
    model: Head
    registry: frozenset
    occupations: frozenset = frozenset()

    def __post_init__(self):
        from .reference11dz import Extension
        from .attribute11ea import Open
        from .select11eb import Selector
        from .alias11ef import AliasHead
        if (type(self.parent) is not Guarded or type(self.model) not in (Head, Extension, Open, Selector, AliasHead)
                or type(self.registry) is not frozenset or not all(map(_name, self.registry))
                or type(self.occupations) is not frozenset
                or not all(type(w) is str and re.fullmatch('[a-z]{1,64}', w)
                           for w in self.occupations)):
            raise ValueError('invalid observer or inventory')

    @property
    def reader(self):
        return self.parent.reader

    def route(self, text, names):
        if (type(text) is not str or type(names) is not tuple or len(names) != 2
                or not all(map(_name, names)) or names[0] == names[1]):
            return None, 'invalid'
        words = text.split(' ')
        titles = [i for i, w in enumerate(words) if w in self.occupations]
        listed = self.registry.intersection(words)
        if not listed and not titles:
            return self.parent.discover(text, names), 'parent'
        roster = self.registry.union(names)
        if titles:
            if len(titles) != 1:
                return None, 'invalid'
            i = titles[0]
            if not i or words[i-1].lower() not in ('a', 'an', 'the') or 'Anonymous' in roster.union(words):
                return None, 'invalid'
            words[i-1:i+1] = ['Anonymous']
            roster = roster.union({'Anonymous'})
            # In reports with an occupational title, re-use DR's narrow noun
            # cue only for a second candidate immediately after the article.
            possible = [j for j, w in enumerate(words) if w.islower()
                        and w.endswith('s') and w not in ('is', 'as')]
            nouns = [j for j in possible if j and words[j-1].lower() == 'the']
            if len(possible) == 2 and len(nouns) == 1 and words[nouns[0]] not in _HAZARDS:
                words[nouns[0]] = 'item'
        people = tuple(sorted(roster.intersection(words)))
        if not set(names).issubset(people):
            return None, 'invalid'
        try:
            frame = parse(' '.join(words), people)
        except ValueError:
            return None, 'invalid'
        event = self.model.predict(frame)
        if event is None:
            return None, 'operator' if frame.blocked else 'uncertain'
        if {event[0], event[2]} != set(names):
            return None, 'other'
        return event, 'selected'

    def discover(self, text, names):
        return self.route(text, names)[0]


@dataclass(frozen=True, slots=True)
class Duet:
    """Readers are bound by the caller to the two positions of the same packet."""
    left: "Bound | Intake"
    right: "Bound | Intake"
    texts: tuple
    bound_gate: "ObservationGate | None" = None

    def __post_init__(self):
        from .intake11ec import Intake
        from .observe11ee import ObservationGate
        if (type(self.left) not in (Bound, Intake) or type(self.right) is not type(self.left)
                or self.left.reader.roles != self.right.reader.roles
                or type(self.texts) is not tuple or len(self.texts) != 2
                or not all(type(t) is str and t for t in self.texts)
                or self.texts[0] == self.texts[1]):
            raise ValueError('two reports with compatible readers required')
        if type(self.left) is Intake:
            if type(self.bound_gate) is not ObservationGate or not self.bound_gate.accepts(self.texts):
                raise ValueError('intakes require a current observation for these reports')
        elif self.bound_gate is not None:
            raise ValueError('legacy readers cannot bind an intake gate')

    @property
    def reader(self):
        return self.left.reader

    def discover(self, text, names):
        if type(text) is not str:
            return None
        if text == self.texts[0]:
            return self.left.discover(text, names)
        if text == self.texts[1]:
            return self.right.discover(text, names)
        return None
