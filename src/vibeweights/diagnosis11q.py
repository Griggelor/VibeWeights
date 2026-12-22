"""Private alternatives. No teacher, exam, current world or stored population writes."""
from itertools import product
from random import Random

from .curiosity11q import invent
from .worlds11p import Composite

LOCAL = ('local',)
RECALL = ('recall',)
TURN = ('turn',)


def alternatives():
    # Compose old transitions, either orientation, two reference fields and
    # saturating or reflecting operations. These are replaceable search settings.
    return [LOCAL, RECALL, TURN] + list(product(('low', 'high', 'reflect', 'invert'),
                                                (5, 1), (1, -1)))


def family(rule):
    return rule[0] if len(rule) == 1 else 'expand'


class Archive:
    def __init__(self, base, spec):
        self.base = base
        self.prior = Composite(base.model['nodes'], spec) if spec else base
        self.rules = alternatives()
        self.cache = {}

    def votes(self, x):
        if x not in self.cache:
            v = x[:5]+x[-1:]
            old, active = self.base.step(v)
            turned, _ = self.base.step(v[:3]+(-v[3],)+v[4:])
            prior, hit = self.prior.step(v)
            values = [(old, active), (prior, hit), (turned, active)]
            for op, field, orientation in self.rules[3:]:
                val = old if orientation == 1 else turned
                ref = x[field]
                if active:
                    val = {'low': min(val, ref), 'high': max(val, ref),
                           'reflect': ref+abs(val-ref), 'invert': ref-abs(val-ref)}[op]
                values.append((val, active))
            self.cache[x] = tuple((int(val >= x[-1]), int(bit)) for val, bit in values)
        return self.cache[x]

    def scores(self, cue, confirmed, omit=None):
        # A weak first source can be contradicted. Repetitions from one source
        # are not independent votes. Retain every hypothesis for future review.
        trusted = dict(confirmed)
        records = [(x, y, 3) for x, y in trusted.items()]
        if cue and cue[0] not in trusted:
            records.append((*cue, 1))
        costs = [sum(weight*(self.votes(x)[i] != y) for x, y, weight in records)
                 for i in range(len(self.rules))]
        return {i: loss for i, loss in enumerate(costs) if family(self.rules[i]) != omit}

    def choose(self, cue, confirmed, omit=None):
        costs = self.scores(cue, confirmed, omit)
        return min(costs, key=costs.get)

    def question(self, cue, confirmed, mode, seed, value, eligible):
        prior = ([cue[0]] if cue else []) + [x for x, _ in confirmed]
        costs = self.scores(cue, confirmed)
        weights = [2.**(-loss) for loss in costs.values()]
        def features(x):
            return value.features(x, [v[0] for v in self.votes(x)], weights)
        if mode == 'repeat' or (mode == 'verify' and not confirmed):
            x = cue[0]
            return x, features(x), 1, 0
        own = mode not in ('offered', 'random')
        pool, attempts = invent(seed, prior if own else [], eligible=eligible)
        if len(pool) != 16:
            raise RuntimeError('unequal search budget')
        fs = [features(x) for x in pool]
        if mode == 'random':
            i = Random(str(seed)+'/index').randrange(len(pool))
        elif mode == 'disagree':
            i = max(range(len(pool)), key=lambda j: fs[j][1])
        elif mode in ('value', 'verify', 'offered'):
            i = max(range(len(pool)), key=lambda j: value.estimate(fs[j]))
        else:
            raise ValueError('unknown policy')
        return pool[i], fs[i], len(pool), attempts
