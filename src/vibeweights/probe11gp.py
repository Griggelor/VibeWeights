"""One opportunity buys one observation or one transferable row.

The trusted host sees the world and owns all deliveries. The policy sees
availability, paid evidence and local weights, never a preview of a donor.
"""
from dataclasses import dataclass, replace
from fractions import Fraction
import json

from . import fused11gm as gm
from .specialists11gh import Expert, Team, UNIT, dot, name, normalized, pin, reliability, rounded, vector, wire


@dataclass(frozen=True, slots=True)
class Move:
    kind: str
    word: str = ''
    source: str = ''

    def __post_init__(self):
        if type(self.kind) is not str or self.kind not in ('check', 'teach', 'import', 'pass'):
            raise ValueError('unknown move')
        if type(self.word) is not str or type(self.source) is not str:
            raise ValueError('bad identity')
        if self.kind == 'pass':
            if self.word or self.source:
                raise ValueError('pass cannot carry arguments')
        else:
            name(self.word)
            if self.kind == 'teach':
                if self.source:
                    raise ValueError('unexpected teacher')
            else:
                name(self.source)

    def fields(self):
        return self.kind, self.word, self.source


def _items(data, width):
    if (type(data) is not tuple or any(type(r) is not tuple or len(r) != width for r in data)):
        raise ValueError('mutable or malformed records')


def _number(n):
    if type(n) is not int or n < 0:
        raise ValueError('not a nonnegative integer')
    return n


def _balance(total, count):
    if type(total) is not int or abs(total) > _number(count):
        raise ValueError('unreachable check tally')


def _data(value):
    # A textual representation cannot stand in for a delivered byte string.
    return ['bytes', value.hex()] if type(value) is bytes else ['observation', value]


@dataclass(frozen=True, slots=True)
class Workshop:
    owner: str
    local: Expert
    counts: tuple
    offers: tuple
    checks: tuple = ()       # current net wins and trials by source and activity
    deliveries: tuple = ()   # frozen evidence at purchase, raw learned coefficients
    retired: tuple = ()
    costs: tuple = (0, 0, 0, 0)
    history: str = ''
    mode: str = 'selected'

    @classmethod
    def start(cls, owner, local, counts, offers, mode='selected'):
        return cls(owner, local, tuple(sorted(counts.items())), tuple(sorted(offers)), mode=mode)

    def __post_init__(self):
        name(self.owner)
        if type(self.local) is not Expert or type(self.mode) is not str or self.mode not in (
                'selected', 'once', 'uniform', 'gh', 'gap', 'target', 'round'):
            raise ValueError('invalid receiver or policy')
        _items(self.counts, 2)
        widths = {w: len(v) for w, v in self.local.weights}
        if tuple(name(w) for w, _ in self.counts) != tuple(widths):
            raise ValueError('incompatible counts')
        for (w, values), (_, n) in zip(self.local.weights, self.counts, strict=True):
            if not _number(n) and any(values):
                raise ValueError('nonzero prior without examples')
        for records, size in ((self.offers, 2), (self.checks, 4), (self.deliveries, 5), (self.retired, 2)):
            _items(records, size)
            keys = [(name(row[0]), name(row[1])) for row in records]
            if (keys != sorted(set(keys)) or any(w not in widths for _, w in keys)
                    or not set(keys).issubset(self.offers)):
                raise ValueError('unknown or duplicate offer')
        seen = (*[r[:2] for r in self.checks], *[r[:2] for r in self.deliveries], *self.retired)
        if len(set(seen)) != len(seen):
            raise ValueError('offer already settled')
        if type(self.costs) is not tuple or len(self.costs) != 4:
            raise ValueError('invalid costs')
        paid = sum(map(_number, self.costs))
        if (type(self.history) is not str or len(self.history) != (64 if paid else 0)
                or any(c not in '0123456789abcdef' for c in self.history)
                or self.costs[2] != len(self.deliveries)+len(self.retired)
                or self.costs[1] > sum(n for _, n in self.counts)):
            raise ValueError('inconsistent revision')
        for _, _, total, n in self.checks:
            _balance(total, n)
            if not n:
                raise ValueError('empty check')
        for _, w, total, n, values in self.deliveries:
            _balance(total, n)
            vector(values, widths[w])
            if self.mode in ('selected', 'once') and total < 1:
                raise ValueError('unearned import')
        if sum(r[3] for r in self.checks+self.deliveries) > self.costs[0]:
            raise ValueError('unpaid evidence')

    def pack(self):
        loc = self.local.source, self.local.origin, self.local.weights
        return wire(['gp-1', self.owner, loc, self.counts, self.offers, self.checks, self.deliveries,
                     self.retired, self.costs, self.history, self.mode])

    @classmethod
    def restore(cls, raw, expected):
        if type(raw) is not bytes or pin(raw) != expected:
            raise ValueError('unconfirmed workshop')
        try:
            _, owner, local, counts, offers, checks, deliveries, retired, costs, history, mode = json.loads(raw)
            source, origin, weights = local
            expert = Expert(source, origin, tuple((w, tuple(v)) for w, v in weights))
            paired = tuple((s, w, t, n, tuple(v)) for s, w, t, n, v in deliveries)
            state = cls(owner, expert, tuple(map(tuple, counts)), tuple(map(tuple, offers)),
                        tuple(map(tuple, checks)), paired, tuple(map(tuple, retired)), tuple(costs), history, mode)
        except (ValueError, TypeError) as err:
            raise ValueError('invalid stored workshop') from err
        if state.pack() != raw:
            raise ValueError('noncanonical workshop')
        return state

    def head(self):
        if self.mode == 'gh':
            members = [Expert.build(wire([s, w]).decode(), s, {w: values})
                       for s, w, _, _, values in self.deliveries]
            return gm.fuse(Team.build(self.owner, members, self.local))
        local = dict(self.local.weights)
        values = {w: list(normalized(v)) for w, v in local.items()}
        for s, w, score, n, raw in self.deliveries:
            gain = UNIT
            if self.mode in ('selected', 'once'):
                # Positive paid advantage sustains a nonzero contribution
                # even if no local direction exists yet.
                gain = rounded(2*UNIT*score, n+2)+2*reliability(local[w], raw)
            for i, x in enumerate(normalized(raw)):
                values[w][i] += rounded(x*gain, UNIT)
        return gm.Head.build({w: tuple(v) for w, v in values.items()})

    def choose(self, demand, remaining):
        if (_number(remaining) < 1 or type(demand) is not dict or set(demand) != dict(self.counts).keys()
                or any(type(d) is not int or d < 0 for d in demand.values())):
            raise ValueError('invalid demand or remaining budget')
        if not any(demand.values()):
            return Move('pass')
        count = dict(self.counts)
        checks = {(s, w): (t, n) for s, w, t, n in self.checks}
        closed = set(self.retired) | {r[:2] for r in self.deliveries}
        ready = [(s, w) for s, w in self.offers if (s, w) not in closed and demand[w]]
        if self.mode in ('uniform', 'gh', 'gap'):
            for s, w in sorted(ready, key=lambda p: -demand[p[1]]):
                if self.mode != 'gap' or count[w] == 0:
                    return Move('import', w, s)
        if self.mode == 'round':
            return Move('teach', min((w for w in count if demand[w]), key=lambda w: (count[w], w)))
        peak = max(demand.values())
        options = [(Fraction(peak, 12), Move('pass'))] if self.mode == 'selected' else []
        for w, n in self.counts:
            if demand[w]:
                options.append((Fraction(demand[w], n+5), Move('teach', w)))
        if self.mode in ('selected', 'once'):
            for s, w in ready:
                net, n = checks.get((s, w), (0, 0))
                if net > 0:
                    options.append((Fraction(demand[w]*net, n+2), Move('import', w, s)))
                elif remaining > 1 and not net and (self.mode != 'once' or not n):
                    options.append((Fraction(demand[w], 4*(n+1)), Move('check', w, s)))
        return max(options, key=lambda p: p[0])[1]

    def question(self, move, pool):
        if type(move) is not Move or move.kind not in ('check', 'teach') or type(pool) is not tuple or not pool:
            raise ValueError('invalid query')
        current = self.head()
        return min(pool, key=lambda x: abs(current.score(move.word, x)))

    def approval(self, move, outcome, feature=()):
        return pin(wire(['gp-event-1', pin(self.pack()), move.fields(), _data(outcome), feature]))

    def observe(self, move, outcome, expected, feature=()):
        if type(move) is not Move or expected != self.approval(move, outcome, feature):
            raise ValueError('unconfirmed choice or feedback')
        kind, w, s = move.fields()
        key = s, w
        if kind in ('import', 'check') and (key not in self.offers or key in self.retired
                or any(r[:2] == key for r in self.deliveries)):
            raise ValueError('unavailable offer')
        if kind == 'check':
            vector(feature, len(dict(self.local.weights)[w]))
        elif type(feature) is not tuple or feature:
            raise ValueError('unexpected input')
        costs = list(self.costs)
        costs[('check', 'teach', 'import', 'pass').index(kind)] += 1
        args = dict(costs=tuple(costs), history=expected)
        active = {(a, b): (t, n) for a, b, t, n in self.checks}
        net, n = active.get(key, (0, 0))
        if kind == 'check':
            if type(outcome) is not int or outcome not in (-1, 0, 1):
                raise ValueError('invalid comparison')
            active[key] = (net+outcome, n+1)
            args['checks'] = tuple(sorted((a, b, t, k) for (a, b), (t, k) in active.items()))
        elif kind == 'teach':
            if (type(outcome) is not tuple or len(outcome) != 2 or type(outcome[1]) is not int
                    or outcome[1] not in (-1, 1)):
                raise ValueError('invalid lesson')
            args['local'] = Team.build(self.owner, (), self.local).learn(((w, *outcome),)).local
            args['counts'] = tuple((v, k+int(v == w)) for v, k in self.counts)
        elif kind == 'import':
            if type(outcome) is not bytes:
                raise ValueError('expected GM packet')
            model = gm.Head.restore(outcome, pin(outcome))
            if len(model.weights) != 1 or model.weights[0][0] != w:
                raise ValueError('wrong delivered scope')
            args['deliveries'] = tuple(sorted((*self.deliveries, (s, w, net, n, model.weights[0][1]))))
        elif outcome is not None:
            raise ValueError('no reward for pass')
        if kind in ('teach', 'import'):
            # Checks compare to the exact prior head on this activity.
            args['checks'] = tuple(r for r in self.checks if r[1] != w)
        return replace(self, **args)

    def withdraw(self, source, word):
        key = name(source), name(word)
        retained = tuple(r for r in self.deliveries if r[:2] != key)
        if retained == self.deliveries:
            raise ValueError('no active delivery')
        return replace(self, deliveries=retained, retired=tuple(sorted((*self.retired, key))),
                       checks=tuple(r for r in self.checks if r[1] != word))
