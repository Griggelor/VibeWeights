"""Learn when to withhold a direct proposal and when evidence can cross a link."""
from dataclasses import dataclass
import json
import math
if __package__:
    from .bridge11bn import Bridge, unique, canonical
    from .strategy11bo import Planner, allocate
else:
    from bridge11bn import Bridge, unique, canonical
    from strategy11bo import Planner, allocate


def signals(bridge, key):
    node = bridge.nodes[key]
    raw = node['raw']
    votes = [bridge.nodes[k] for k in sorted(bridge.links[key])]
    distances = list(bridge.links[key].values())
    coverage = len(bridge.anchors)/sum(k.startswith('fr') for k in bridge.nodes)
    return (1, coverage, node['mutual'], node['margin'], node['learned'] == raw,
            node['learned'] is None, node['margin'] * (node['learned'] == raw),
            len(votes), sum(v['raw'] == raw for v in votes),
            sum(v['learned'] == raw for v in votes),
            sum(v['learned'] is None for v in votes),
            sum(v['mutual'] and v['raw'] == raw for v in votes),
            sum(v['mutual'] and v['raw'] != raw for v in votes),
            max(distances, default=0), min(distances, default=0),
            sum(v['margin'] * (1 if v['learned'] == raw else -1) for v in votes),
            sum(v['margin'] for v in votes if v['learned'] is None),
            coverage * node['mutual'])


@dataclass(frozen=True)
class Filter:
    weights: tuple

    def __post_init__(self):
        if (type(self.weights) is not tuple or len(self.weights) != 3 or
                not all(type(row) is tuple and len(row) == 18 and
                        all(type(w) is float and abs(w) < 100 for w in row)
                        for row in self.weights)):
            raise ValueError('invalid filter')

    def encode(self):
        return canonical(dict(version='vote-1', weights=self.weights))

    @classmethod
    def load(cls, data):
        try:
            d = json.loads(data, object_pairs_hook=unique)
            obj = cls(tuple(tuple(row) for row in d['weights']))
            if obj.encode() != data:
                raise ValueError('noncanonical filter')
            return obj
        except (KeyError, TypeError, RecursionError) as exc:
            raise ValueError('invalid filter') from exc

    def estimate(self, b, key):
        x = signals(b, key)
        z = [math.fsum(w*v for w, v in zip(row, x, strict=True)) for row in self.weights]
        p = [math.exp(v-max(z)) for v in z]
        correct, gap, _ = [v/sum(p) for v in p]
        direct = 5*(1-correct)
        decline = 1-gap
        return (b.nodes[key]['raw'] if direct < decline else None, min(direct, decline))


class Adviser:
    """A local veto has precedence over a fully confirmed but unsupported transfer."""
    def __init__(self, graph, rule, model):
        self.b = Bridge(graph)
        self.local = {k: model.estimate(self.b, k) for k in self.b.nodes
                      if not k.startswith('en')}
        self.planner = Planner(graph, rule)

    def plan(self, history, budget=12):
        # Even a perfect lesson cannot save more than the estimated local loss.
        options = {}
        for key, (gain, harm) in self.planner.effects.items():
            room = math.fsum(self.local[p][1] for p in self.b.links[key])
            options[key] = history.values(min(gain, room), harm)
        return allocate(options, budget)

    def read(self, book, key):
        if self.b.identity != book.identity:
            raise ValueError('incompatible evidence graph')
        report = book.read(key)
        if key not in self.local:
            return report
        origin, value = report['source'], report['candidate']
        local, _ = self.local[key]
        if origin is not None:
            others = [p for p in self.b.links[origin] if p != key]
            triangle = any(p in self.b.links[key] for p in others)
            peer = self.b.nodes[key]
            supported = value == peer['raw'] or value == peer['learned']
            # No overwrite of a strong conflicting proposal on an isolated edge.
            # A novel positive assignment needs direct support or a closed triangle.
            # Mutual proximity alone also connects some homonyms. An anchor
            # crossing a triangle must have a witness on the foreign side.
            witness = any(value in (self.b.nodes[p]['raw'], self.b.nodes[p]['learned'])
                          for p in others)
            if value == local or supported or (triangle and (value is None or witness)):
                return dict(**report, route='lesson')
        return dict(candidate=local, action='gap' if local is None else 'review',
                    source=None, sources=[], route='veto' if origin else 'local')
