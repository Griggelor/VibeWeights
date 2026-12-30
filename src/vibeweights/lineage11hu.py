"""Recompose paid GP2 rows when two intermediaries share an origin.

The host owns the aligned weights and exact source identities. Attribution
is structural, not an estimate of whether a coefficient changes an answer.
"""
from collections import Counter
from dataclasses import dataclass, replace

from .fused11gm import Head, wire
from .fusion11gp2 import WIDTH, basis
from .specialists11gh import Expert, Team, dot, observation, vector

ORIGINS = 'ABCD'
LINKS = {'X': 'ABC', 'Y': 'BCD'}
ORDERS = ('XY', 'YX')


@dataclass(frozen=True, slots=True)
class Pupil:
    """The local head never contains imports. Only the current batch votes."""
    local: Expert
    counts: tuple
    batch: tuple

    def __post_init__(self):
        if (type(self.local) is not Expert or type(self.counts) is not tuple
                or type(self.batch) is not tuple or not self.batch):
            raise ValueError('missing paid batch')
        sizes = {w: len(v) for w, v in self.local.weights}
        used = Counter()
        for record in self.batch:
            w, x, y = observation(record)
            if w not in sizes or y not in (-1, 1):
                raise ValueError('invalid own observation')
            vector(x, sizes[w])
            used[w] += 1
        if (any(type(pair) is not tuple or len(pair) != 2 for pair in self.counts)
                or tuple(w for w, _ in self.counts) != tuple(sizes)
                or any(type(n) is not int or not 0 < used[w] <= n for w, n in self.counts)):
            raise ValueError('incomplete or unpaid instruction')

    @classmethod
    def teach(cls, prior, counts, batch):
        if type(batch) is not tuple:
            raise ValueError('mutable observations')
        totals = Counter(dict(counts))
        if (type(counts) is not tuple or tuple(sorted(totals.items())) != counts
                or set(totals) != dict(prior.weights).keys()
                or any(type(n) is not int or n < 0 for n in totals.values())
                or any(not totals[w] and any(v) for w, v in prior.weights)):
            raise ValueError('invalid previous lesson counts')
        local = Team.build('site', (), prior).learn(batch).local
        totals.update(w for w, _, _ in batch)
        return cls(local, tuple(sorted(totals.items())), batch)

    def supports(self, word, row):
        return sum(1 if (dot(x, row) < 0) == (y < 0) else -1
                   for w, x, y in self.batch if w == word) > 0

    def combine(self, word, rows, fit):
        own = dict(self.local.weights)[word]
        if not rows:
            return own
        return tuple(dot(column, fit) for column in basis(own, dict(self.counts)[word], rows))


@dataclass(frozen=True, slots=True)
class Result:
    head: Head
    # Each accepted delivery carries the activity, sender and contributing roots.
    routes: tuple
    overlaps: tuple


@dataclass(frozen=True, slots=True)
class Ledger:
    """Bounded two-level graph. No cached routes survive a change of state."""
    receiver: Pupil
    roots: tuple
    relays: tuple

    def __post_init__(self):
        if type(self.receiver) is not Pupil or type(self.roots) is not tuple or type(self.relays) is not tuple:
            raise ValueError('invalid receiver or mutable ledger')
        if any(type(r) is not Expert for r in self.roots) or any(type(p) is not Pupil for p in self.relays):
            raise ValueError('invalid contributor')
        receiver = self.receiver.local
        shape = tuple((w, len(v)) for w, v in receiver.weights)
        if {receiver.source, receiver.origin}.intersection((*ORIGINS, *LINKS)):
            raise ValueError('receiver cannot be a contributor')
        for group, allowed in ((self.roots, tuple(ORIGINS)), (tuple(p.local for p in self.relays), LINKS)):
            names = tuple(r.source for r in group)
            if names != tuple(sorted(set(names))) or any(
                    r.source not in allowed or r.source != r.origin
                    or tuple((w, len(v)) for w, v in r.weights) != shape for r in group):
                raise ValueError('ambiguous origin or incompatible delivery')

    def pack(self):
        def state(p):
            return p.local.source, p.local.origin, p.local.weights, p.counts, p.batch
        return wire(['hu-1', state(self.receiver), [(r.source, r.weights) for r in self.roots],
                     [state(p) for p in self.relays]])

    def withdraw(self, source):
        if type(source) is not str:
            raise ValueError('invalid source')
        remaining = replace(self, roots=tuple(r for r in self.roots if r.source != source),
                            relays=tuple(p for p in self.relays if p.local.source != source))
        if remaining == self:
            raise ValueError('absent source')
        return remaining

    def compose(self, fit, mode='partial', order='XY'):
        vector(fit, WIDTH)
        if order not in ORDERS or mode not in ('partial', 'reject', 'double', 'local', 'direct', 'flat'):
            raise ValueError('unknown ordering or policy')
        relays = {p.local.source: p for p in self.relays}
        weights, routes, overlaps = {}, [], []
        for word, _ in self.receiver.local.weights:
            roots = {r.source: dict(r.weights)[word] for r in self.roots}
            owned, rows = set(), []
            if mode in ('direct', 'flat'):
                if mode == 'flat':
                    roots.update((s, dict(p.local.weights)[word]) for s, p in relays.items())
                for sender, row in roots.items():
                    if self.receiver.supports(word, row):
                        routes.append((word, sender, (sender,)))
                        rows.append(row)
            elif mode != 'local':
                for sender in order:
                    if sender not in relays:
                        continue
                    pupil = relays[sender]
                    keys = tuple(s for s in LINKS[sender] if s in roots and pupil.supports(word, roots[s]))
                    shared = tuple(s for s in keys if s in owned)
                    if shared:
                        overlaps.append((word, sender, shared))
                        if mode == 'reject':
                            continue
                        if mode == 'partial':
                            keys = tuple(s for s in keys if s not in owned)
                    # GP2 depends on agreement between the remaining contributors.
                    # Subtracting a scaled row from a finished head would be wrong.
                    row = pupil.combine(word, tuple(roots[s] for s in keys), fit)
                    if self.receiver.supports(word, row):
                        routes.append((word, sender, (sender, *keys)))
                        rows.append(row)
                        owned.update(keys)
            weights[word] = self.receiver.combine(word, tuple(rows), fit)
        return Result(Head.build(weights), tuple(routes), tuple(overlaps))
