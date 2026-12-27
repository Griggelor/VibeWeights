"""An isolated role head for references learned from one-token contrasts."""
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re

import numpy as np

from .tensor11cn import parse_json
from .triad11du import Head, rank, rows, target


def inventory(pairs):
    groups = {}
    for left, right in pairs:
        a, b = left.tokens, right.tokens
        diff = [(i, u, v) for i, (u, v) in enumerate(zip(a, b, strict=True)) if u != v]
        if len(diff) != 1 or '#' in diff[0] or '*' in diff[0]:
            raise ValueError('single lexical contrast required')
        i, x, y = diff[0]
        key = tuple(sorted((x, y)))
        # Is the varied word alone, or does it refer back to a named property?
        mode = 'match' if any(w in key and j != i for j, w in enumerate(a)) else 'ordinal'
        if groups.setdefault(key, mode) != mode:
            groups[key] = 'both'
    return tuple(sorted((x, y, mode) for (x, y), mode in groups.items()))


def locate(frame, families):
    words = frame.tokens
    matches = [(m, [i for i, w in enumerate(words) if w in (a, b)])
               for a, b, m in families if a in words or b in words]
    if not matches:
        return None
    if len(matches) != 1:
        return ()
    mode, cues = matches[0]
    if mode == 'match' and len(cues) == 1:
        # A single occurrence cannot link two mentions (e.g. right beside).
        return None
    people = [i for i, w in enumerate(words) if w == '#']
    verb = words.index('*')
    if len(cues) == 1 and (words[verb-1:verb+2] == ('#', '*', '#')
                            or people[0] < verb < people[-1] < cues[0]):
        # A late incidental noun can carry a rank even with intervening adverbs.
        # Keep the original reading when both sides already contain names.
        return None
    if mode == 'ordinal' or mode == 'both' and len(cues) == 1:
        if len(cues) != 1:
            return ()
        # Prefer a close pair without the predicate or the reference between them.
        cue, = cues
        def penalty(pair):
            i, j = pair
            return (int(i < verb < j)+int(i < cue < j), int(j == i+1), j-i)
        pairs = sorted(combinations(people, 2), key=penalty)
        if penalty(pairs[0]) == penalty(pairs[1]):
            return ()
        group = pairs[0]
        marked = {p: str(i)+' '+words[cue] for i, p in enumerate(group)}
    elif len(cues) == 2:
        # A binary relation can state only the first property. Its complement
        # belongs to the second candidate in this restricted construction.
        x, cue = cues
        neighbors = [(i, j) for i, j in zip(people, people[1:]) if i < x < j < cue
                     and not i < verb < j]
        if len(neighbors) != 1:
            return ()
        i, j = neighbors[0]
        marked = {i: str(words[x] == words[cue]), j: str(words[x] != words[cue])}
    else:
        if len(cues) != 3:
            return ()
        # Bind two properties in mention order. A third mention is a reference.
        fits = []
        for i, j in combinations(people, 2):
            for x, y in combinations(cues, 2):
                if not i < x < j < y or words[x] == words[y]:
                    continue
                if i < verb < y:
                    continue
                z, = set(cues)-{x, y}
                fits.append((x-i+y-j, i, j, x, y, z))
        fits.sort()
        if not fits or len(fits) > 1 and fits[0][0] == fits[1][0]:
            return ()
        _, i, j, x, y, cue = fits[0]
        marked = {i: str(words[x] == words[cue]), j: str(words[y] == words[cue])}
    solo, = set(people)-marked.keys()
    side = ('pre' if solo < verb else 'post')+(' near' if abs(solo-verb) == 1 else ' far')
    ref = 'pre' if cue < verb else 'post'
    return tuple((marked.get(p, 'single'), side, ref) for p in people)


def linked(binding):
    return [{'member '+slot: 1.5, 'direct '+side+' '+slot: 2.,
             'ref '+ref+' '+slot: 1., 'alone '+str(slot == 'single')+' '+side: 1.}
            for slot, side, ref in binding]


def extended(frame):
    out = rows(frame)
    pivot = frame.tokens.index('*')
    for j, word in enumerate(frame.tokens):
        for i, row in enumerate(out):
            row[f'{i} {"before" if j < pivot else "after"} {word}'] = .7
    return out


def _fit(examples, features):
    samples, truth = [], []
    for frame, a, b in examples:
        items = features(frame)
        if items:
            samples.extend(items)
            truth.extend(target(frame, a, b))
    keys = sorted(set().union(*(s.keys() for s in samples)))
    if not keys:
        raise ValueError('no eligible lessons')
    x = np.array([[s.get(k, 0.) for k in keys] for s in samples]).reshape(-1, 3, len(keys))
    x = (x-x.mean(axis=1, keepdims=True)).reshape(len(samples), -1)
    y = np.eye(3)[truth]-1/3
    w = x.T @ np.linalg.solve(x@x.T+2*np.eye(len(samples)), y)
    return tuple((k, *(round(float(a), 10) for a in v)) for k, v in zip(keys, w, strict=True))


@dataclass(frozen=True, slots=True)
class Extension:
    base: Head
    extra: Head
    families: tuple
    mode: str

    def __post_init__(self):
        if (type(self.base) is not Head or type(self.extra) is not Head
                or self.mode not in ('linked', 'wide') or self.base.margin != self.extra.margin
                or type(self.families) is not tuple or not self.families
                or any(type(r) is not tuple or len(r) != 3 for r in self.families)):
            raise ValueError('invalid extension')
        words = [w for a, b, _ in self.families for w in (a, b)]
        if (not all(type(w) is str and re.fullmatch('[a-z]{1,64}', w) for w in words)
                or len(set(words)) != len(words) or self.families != tuple(sorted(self.families))
                or any(a >= b or m not in ('ordinal', 'match', 'both') for a, b, m in self.families)):
            raise ValueError('ambiguous indicators')

    @classmethod
    def fit(cls, base, contrasts, mode='linked'):
        pairs = [(a[0], b[0]) for a, b in zip(contrasts[::2], contrasts[1::2], strict=True)]
        families = inventory(pairs)
        features = extended if mode == 'wide' else lambda f: linked(locate(f, families) or ())
        weights = _fit(contrasts, features)
        return cls(base, Head(weights, base.margin, True), families, mode)

    def predict(self, frame):
        if frame.blocked:
            return None
        binding = locate(frame, self.families)
        if binding is None:
            return self.base.predict(frame)
        if self.mode == 'linked' and not binding:
            return None
        values = linked(binding) if self.mode == 'linked' else extended(frame)
        matrix = np.array([[row.get(k, 0.) for k, *_ in self.extra.weights] for row in values])
        order, gap = rank(matrix @ np.array([w[1:] for w in self.extra.weights]))
        return frame.event(order) if gap > max(self.extra.margin, 1e-8) else None

    def pack(self):
        obj = dict(schema='vw-dz-1', mode=self.mode, base=sha256(self.base.pack()).hexdigest(),
                   families=self.families, weights=self.extra.weights)
        return json.dumps(obj, separators=(',', ':'), allow_nan=False).encode()

    @classmethod
    def load(cls, path, digest, base):
        with Path(path).open('rb') as f:
            raw = f.read((4 << 20)+1)
        if len(raw) > (4 << 20) or sha256(raw).hexdigest() != digest:
            raise ValueError('invalid extension digest')
        obj = parse_json(raw)
        if (not isinstance(obj, dict) or type(obj.get('weights')) is not list
                or type(obj.get('families')) is not list
                or not all(type(r) is list for r in obj['weights']+obj['families'])):
            raise ValueError('invalid extension payload')
        model = cls(base, Head(tuple(map(tuple, obj['weights'])), base.margin, True),
                    tuple(map(tuple, obj['families'])), obj.get('mode'))
        if model.pack() != raw:
            raise ValueError('noncanonical or incompatible extension')
        return model
