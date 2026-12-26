"""Learn the marginal value of a lesson. Inference uses only the standard library."""
from dataclasses import dataclass
from hashlib import sha256
import json
import math

if __package__:
    from .bridge11bn import Bridge, canonical, unique
else:
    from bridge11bn import Bridge, canonical, unique


def cues(b, key, peer):
    """No word identifiers, labels, or history in the transferable vector."""
    a, p = b.nodes[key], b.nodes[peer]
    x, y = b.baseline(key), b.baseline(peer)
    # A second language can contradict both proposals.
    others = [b.baseline(k) for k in b.links[key] if k != peer]
    disagree = x != y
    coverage = len(b.anchors) / sum(k.startswith('fr') for k in b.nodes)
    return (1, coverage, a['margin'], p['margin'], b.links[key][peer],
            x is None, y is None, disagree, a['raw'] == p['raw'],
            a['learned'] != x, p['learned'] != y, a['learned'] == p['learned'],
            bool(others), y in others, x in others, disagree and y is not None,
            disagree * coverage, disagree * p['margin'], disagree * b.links[key][peer],
            disagree and y is not None and x in others,
            disagree and y is not None and y in others)


@dataclass(frozen=True)
class Rule:
    weights: tuple

    def __post_init__(self):
        if (type(self.weights) is not tuple or len(self.weights) != 21 or
                not all(type(w) is float and math.isfinite(w) and abs(w) < 100
                        for w in self.weights)):
            raise ValueError('invalid rule')

    @classmethod
    def from_report(cls, raw):
        report = json.loads(raw, object_pairs_hook=unique)
        if (type(report) is not dict or set(report) != {'links', 'format', 'weights'}
                or report['format'] != 'value-1' or type(report['links']) is not int
                or report['links'] < 1 or type(report['weights']) is not list):
            raise ValueError('invalid policy report')
        return cls(tuple(report['weights']))

    def encode(self):
        body = canonical(dict(format='value-1', weights=self.weights))
        return b'VWR1' + sha256(body).digest() + body

    @classmethod
    def load(cls, data):
        if type(data) is not bytes or len(data) > 2048 or len(data) <= 36:
            raise ValueError('invalid rule bytes')
        try:
            obj = cls(tuple(json.loads(data[36:], object_pairs_hook=unique)['weights']))
        except (KeyError, TypeError, RecursionError) as exc:
            raise ValueError('invalid rule') from exc
        if data != obj.encode():
            raise ValueError('damaged or incompatible rule')
        return obj

    def effect(self, b, key):
        return math.fsum(w * x for peer in sorted(b.links[key])
                         for w, x in zip(self.weights, cues(b, key, peer), strict=True))


@dataclass(frozen=True)
class History:
    """Counts from audited pairs. Two wrong answers can agree."""
    pairs: int
    first_ok: int
    both_ok: int
    same_wrong: int

    def __post_init__(self):
        if (any(type(x) is not int for x in vars(self).values()) or
                not 0 <= self.both_ok <= self.first_ok <= self.pairs or
                not 0 <= self.same_wrong <= self.pairs - self.first_ok):
            raise ValueError('inconsistent counts')

    def values(self, gain, harm):
        if not self.pairs:
            return -1., -2.
        n = self.pairs
        return ((self.first_ok*gain - (n-self.first_ok)*harm)/n - 1,
                (self.both_ok*gain - self.same_wrong*harm)/n - 2)


def allocate(values, budget):
    """At most one of the mutually exclusive actions per key, including no action."""
    if type(budget) is not int or budget < 0:
        raise ValueError('invalid budget')
    limit = min(budget, 2*len(values))
    best = [(0., ())] * (limit + 1)
    for key, scores in sorted(values.items()):
        for spent in range(limit, 0, -1):
            for q, score in enumerate(scores, 1):
                if q <= spent and score > 0:
                    old, actions = best[spent-q]
                    if old + score > best[spent][0]:
                        best[spent] = (old + score, actions + ((key, q),))
    return best[limit][1]


class Planner:
    def __init__(self, graph, rule):
        b = Bridge(graph)
        if not any(k.startswith('fr') for k in b.nodes):
            raise ValueError('missing French vocabulary')
        self.effects = {k: (rule.effect(b, k), 5*len(b.links[k]))
                        for k in sorted(b.nodes) if k.startswith('en') and b.links[k]}

    def plan(self, history, budget=12, *, exclude=()):
        skip = set(exclude)
        return allocate({key: history.values(gain, harm)
                         for key, (gain, harm) in self.effects.items() if key not in skip},
                        budget)
