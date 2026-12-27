"""Event binding with a null option and explicit uncertainty over the final class."""
from dataclasses import dataclass
from math import exp, fsum, isfinite
import re

import numpy as np


# No pairing labels or corpus frequencies. Kept fixed across tasks and arms.
BACKGROUND = tuple("""walks runs sleeps eats drinks smiles jumps swims dances travels sits stands
    reads writes thinks talks laughs cries rises falls waits moves listens returns goes stays
    looks drives cooks sings works tries buys sells paints climbs wins plays cleans opens closes
    repairs delivers builds breaks counts enjoys finishes wears guesses throws pushes saves""".split())


def _verb(v):
    return type(v) is str and re.fullmatch('[a-z]{1,64}', v) is not None


@dataclass(frozen=True)
class Case:
    rules: tuple
    facts: tuple
    negative: bool

    def __post_init__(self):
        if (type(self.rules) is not tuple or len(self.rules) != 2 or type(self.facts) is not tuple
                or len(self.facts) > 64 or type(self.negative) is not bool):
            raise ValueError('invalid case')
        for items, width in ((self.rules, 4), (self.facts, 3)):
            for r in items:
                if (type(r) is not tuple or len(r) != width or not _verb(r[1])
                        or any(type(x) is not str or not re.fullmatch('[A-Za-z]{1,64}', x)
                               for x in (r[0], r[2])) or r[0] == r[2]
                        or (width == 4 and type(r[3]) is not bool)):
                    raise ValueError('invalid event')
        a, b = self.rules
        if (a[1] == b[1] or a[3] == b[3] or
                any({r[0], r[2]} != {a[0], a[2]} for r in (b, *self.facts))):
            raise ValueError('expected two people and two different opposing predicates')


class Similarity:
    """Compare two words to the same fixed background, independently of other queries."""
    def __init__(self, vector):
        self.vector = vector
        self.background = np.stack([self._value(w) for w in BACKGROUND])
        self._data = {}

    def _value(self, word):
        vec = np.asarray(self.vector(word), dtype=float)
        if vec.ndim != 1 or not np.isclose(np.linalg.norm(vec), 1., atol=1e-6):
            raise ValueError('expected unit vector')
        return vec.copy()

    def _profile(self, word):
        if word not in self._data:
            vec = self._value(word)
            ref = self.background @ vec
            if word in BACKGROUND:
                ref = np.delete(ref, BACKGROUND.index(word))
            # Cache bounded per host-owned encoder. Never cache a fact or a verdict.
            if len(self._data) >= 512:
                self._data.clear()
            self._data[word] = (vec, float(ref.mean()), max(.02, float(ref.std())))
        return self._data[word]

    def __call__(self, a, b):
        x, m, s = self._profile(a)
        y, n, t = self._profile(b)
        dot = float(x @ y)
        return .5*((dot-m)/s + (dot-n)/t)


@dataclass(frozen=True)
class Result:
    mass: tuple
    # (observed verb, probability of first rule, second rule, neither)
    links: tuple

    @property
    def confidence(self):
        return max(self.mass[:4])

    @property
    def best(self):
        c = self.confidence
        if c <= self.mass[4]+1e-12 or sum(c-p <= 1e-12 for p in self.mass[:4]) != 1:
            return None
        return self.mass.index(c)

    @property
    def decision(self):
        return self.best if self.confidence >= .8 else None


def _choice(gap):
    if not isfinite(gap):
        raise ValueError('invalid score difference')
    return 1/(1+exp(-2*max(-20., min(20., gap))))


def _links(case, score, mode, evidence):
    verbs = sorted({v for _, v, _ in case.facts})
    rules = [r[1] for r in case.rules]
    scores = {}
    for w in verbs:
        if w in rules or mode == 'identity':
            scores[w] = tuple(32. if r == w else -32. for r in rules)
        else:
            scores[w] = tuple(float(score(r, w)) for r in rules)
        if any(not isfinite(v) for v in scores[w]):
            raise ValueError('nonfinite match')
    if mode == 'forced' and len(verbs) == 2:
        u, v = verbs
        a, b = scores[u], scores[v]
        gap = (a[0]+b[1])-(a[1]+b[0])
        if u in rules:
            p = float(u == rules[0])
        elif v in rules:
            p = float(v == rules[1])
        else:
            p = _choice(gap)
        # A tie is between two whole permutations, not independent half-links.
        return ((u, p, 1-p, 0.), (v, 1-p, p, 0.))
    links = []
    for w, (a, b) in scores.items():
        if w in rules:
            p = [float(r == w) for r in rules]+[0.]
        elif mode == 'identity':
            p = [0., 0., 1.]
        elif mode == 'forced':
            left = _choice(a-b)
            p = [left, 1-left, 0.]
        else:
            p = [exp(2*(max(-6., min(10., z))-2)) for z in (a, b)]+[1.]
            decisions = [evidence.get((r, w)) for r in rules]
            if any(d is not None and type(d) is not bool for d in decisions):
                raise ValueError('invalid testimony')
            if decisions == [True, True]:
                raise ValueError('mutually exclusive bindings')
            if True in decisions:
                p = [float(d is True) for d in decisions]+[0.]
            else:
                for i, d in enumerate(decisions):
                    if d is False:
                        p[i] = 0.
        total = fsum(p)
        links.append((w, *(v/total for v in p)))
    return tuple(links)


def infer(case, counts, score, mode='open', *, evidence=None):
    """Marginalize predicate assignments through the original 32-row DC/DE map."""
    if (type(case) is not Case or not isinstance(counts, np.ndarray)
            or counts.dtype != np.dtype('<u4') or counts.shape != (32, 4)
            or mode not in ('open', 'forced', 'identity')):
        raise ValueError('invalid readout')
    if evidence is not None and (type(evidence) is not dict or mode != 'open'):
        raise ValueError('unexpected evidence')
    links = _links(case, score, mode, evidence or {})
    active = {0: 1.}
    for w, left, right, neither in links:
        directions = {(a, b) for a, v, b in case.facts if v == w}
        flags = [1 << i if (a, b) in directions else 0 for i, (a, _, b, _) in enumerate(case.rules)]
        if mode == 'forced' and len(links) == 2:
            if w == links[0][0]:
                previous = flags
            else:
                active = {}
                for bits, p in ((previous[0] | flags[1], right), (previous[1] | flags[0], left)):
                    active[bits] = active.get(bits, 0.)+p
            continue
        new = {}
        for state, weight in active.items():
            for flag, p in zip([*flags, 0], [left, right, neither], strict=True):
                key = state | flag
                new[key] = new.get(key, 0.)+weight*p
        active = new
    high = (4*case.rules[0][3]+8*case.rules[1][3]+16*case.negative)
    mass = [0.]*5
    for bits, p in active.items():
        labels = np.flatnonzero(counts[high+bits])
        mass[int(labels[0]) if len(labels) == 1 else 4] += p
    if abs(fsum(mass)-1.) > 1e-10:
        raise ArithmeticError('lost assignment mass')
    return Result(tuple(mass), links)
