"""Use a frozen DZ head on temporary descriptions, scoped to one observation."""
from dataclasses import dataclass
from itertools import combinations

import numpy as np

from .reference11dz import Extension, linked
from .triad11du import rank


_CONNECTORS = frozenset("""
    in of a an the who whom that which is are at as and or from on by near beside
    with to for then where while when only next one there here it both all after before
""".split())


def descriptions(tokens):
    """Propose one property per name, without keeping any vocabulary between calls."""
    people = [i for i, t in enumerate(tokens) if t == '#']
    result = {}
    for p in people:
        for i in range(p+1, len(tokens)):
            if tokens[i] in ('#', '*'):
                break
            if tokens[i] not in _CONNECTORS:
                result[p] = i
                break
    return result


def detect(frame, *, parallel=False, strict=False):
    words = frame.tokens
    verb = words.index('*')
    people = [i for i, t in enumerate(words) if t == '#']
    if words[verb-1:verb+2] == ('#', '*', '#'):
        return None
    attributes = descriptions(words)
    candidates = []
    for i, j in combinations(attributes, 2):
        x, y = attributes[i], attributes[j]
        if i < verb < y or words[x] == words[y]:
            continue
        mentions = [q for q, w in enumerate(words) if w in (words[x], words[y])
                    and q not in (x, y)]
        if (not 1 <= len(mentions) <= 2 or any(i < q < y for q in mentions)
                or len({words[q] for q in mentions}) != len(mentions)):
            continue
        solo, = set(people)-{i, j}
        # A recurring grammatical introduction is evidence for a pair of
        # descriptions. It permits fronted objects as well as subject-first text.
        aligned = words[i+1:x] == words[j+1:y] and bool(words[i+1:x])
        if strict and not aligned:
            continue
        if len(mentions) == 1:
            # One argument is the property, the other is a directly named person.
            q, = mentions
            if (solo < verb) == (q < verb) and not (parallel and aligned):
                continue
        elif not mentions[0] < verb < mentions[1]:
            continue
        candidates.append((i, j, solo, x, y, mentions, aligned))
    if not candidates:
        return None
    if parallel and any(row[-1] for row in candidates):
        candidates = [row for row in candidates if row[-1]]
    if len(candidates) != 1:
        return ()
    i, j, solo, x, y, mentions, _ = candidates[0]
    bindings = []
    for q in mentions:
        ref = 'pre' if q < verb else 'post'
        side = 'post' if q < verb else 'pre'
        # For two mentions, ask the two role questions separately using the
        # third slot as a temporary counterpart. It cannot appear in the result.
        if len(mentions) == 1 and parallel:
            side = 'pre' if solo < verb else 'post'
        side += ' near' if len(mentions) == 2 or abs(solo-verb) == 1 else ' far'
        marks = {i: str(words[x] == words[q]), j: str(words[y] == words[q])}
        binding = tuple((marks.get(p, 'single'), side, ref) for p in people)
        bindings.append((binding, int(q > verb), people.index(solo)))
    return tuple(bindings)


@dataclass(frozen=True, slots=True)
class Open:
    parent: Extension
    parallel: bool = False
    strict: bool = False

    def __post_init__(self):
        if (type(self.parent) is not Extension or self.parent.mode != 'linked'
                or type(self.parallel) is not bool or type(self.strict) is not bool
                or (self.strict and not self.parallel)):
            raise ValueError('expected a linked reader')

    def infer(self, frame):
        if frame.blocked:
            return None, 'operator'
        if any(t in frame.tokens for a, b, _ in self.parent.families for t in (a, b)):
            return self.parent.predict(frame), 'known'
        bindings = detect(frame, parallel=self.parallel, strict=self.strict)
        if bindings is None:
            return self.parent.predict(frame), 'base'
        if not bindings:
            return None, 'ambiguous'
        weights = self.parent.extra.weights
        w = np.array([r[1:] for r in weights])
        chosen = []
        for binding, role, single in bindings:
            matrix = np.array([[row.get(k, 0.) for k, *_ in weights] for row in linked(binding)])
            order, gap = rank(matrix @ w)
            if gap <= max(self.parent.extra.margin, 1e-8):
                return None, 'uncertain'
            if len(bindings) == 1:
                return frame.event(order), 'single'
            if order[1-role] != single:
                return None, 'conflict'
            chosen.append(order[role])
        if len(set(chosen)) != 2:
            return None, 'conflict'
        return frame.event(chosen), 'double'

    def predict(self, frame):
        return self.infer(frame)[0]
