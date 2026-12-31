"""One causal actor. Cache only the irrevocably settled prefix of an IX log."""
from dataclasses import dataclass
import json
from math import sumprod
from uuid import uuid4

from .choice11ht import fuse, project
from .live11ix import Live, PENDING, Ticket
from .source11is import Evidence, Receiver
from .specialists11gh import UNIT, name, normalized, pin, rounded, vector, wire
from .transfer11gz import Decision

ARMS = ('fixed', 'ix', 'if', 'gate_if')


@dataclass(frozen=True, slots=True)
class Work:
    visible: int = 0     # closed, including final loss
    known: int = 0       # with a reported target
    suffix: int = 0      # known beyond the first outstanding ticket
    projected: int = 0   # IF updates actually executed
    reset: int = 0       # previously cached IF steps lost to a new prior


@dataclass(frozen=True, slots=True)
class _Bank:
    """Sufficient IF state from effort11hy, excluding signals for other routes."""
    base: tuple
    warm: tuple
    other: tuple
    cold: tuple
    recent: tuple = ()
    mass: tuple = (4, 8, 1, 1, 1, 1)

    @classmethod
    def start(cls, base):
        return cls(base, base, tuple(-v for v in base), (0,)*len(base))

    def panel(self):
        recent = tuple(map(sum, zip(*self.recent, strict=True))) if self.recent else (0,)*len(self.base)
        return self.base, self.warm, tuple(-v for v in self.base), self.other, self.cold, recent

    def add(self, x, y):
        odds = [m*(3 if (sumprod(r, x) < 0) == (y < 0) else 1)
                for m, r in zip(self.mass, self.panel(), strict=True)]
        total = sum(odds)
        mass = tuple(rounded(UNIT*(378*v+total), 384*total) for v in odds)
        recent = self.recent[-3:] + (tuple(y*v for v in x),)
        paths = (project(row, (x, y)) for row in (self.warm, self.other, self.cold))
        return _Bank(self.base, *paths, recent, mass)

    def weights(self):
        return tuple(sumprod(self.mass, col) for col in zip(*map(normalized, self.panel()), strict=True))


def _event(entry):
    ticket, status = entry
    x = ticket.choice.feature
    if status == PENDING:
        raise ValueError('unresolved ticket')
    return (x, None) if status == 'missing' else ticket.choice.observe(status == 'correct')


def _mean(total, n):
    return rounded(total, n) if n else 0


class _Ratings:
    """Prefix sums of donor accuracy and benefit against its omission."""
    def __init__(self, receiver):
        self.receiver = receiver
        self.static = receiver.evidence().features
        self.prefix = [((0, 0),)*len(self.static)]

    def _record(self, totals, event):
        x, y = event
        ticket = self.receiver.ballot(x)
        bit = int(y < 0)
        right = ticket.chosen.answer == bit
        return tuple((score + (100 if vote == bit else -100),
                      margin + 100*(right - (omit == bit)))
                     for (score, margin), vote, omit in zip(
                         totals, ticket.votes, ticket.omitted, strict=True))

    def features(self, known, rest):
        if not self.static:
            return ()
        for j in range(len(self.prefix)-1, len(known)):
            self.prefix.append(self._record(self.prefix[-1], known[j]))
        n = len(known) + len(rest)
        first = n//3
        totals = self.prefix[-1]
        early = self.prefix[first] if first <= len(known) else None
        for j, event in enumerate(rest, len(known)+1):
            totals = self._record(totals, event)
            if j == first:
                early = totals
        rows = []
        for feature, (score, margin), (opening, _) in zip(self.static, totals, early, strict=True):
            result = _mean(score, n)
            begin = _mean(opening, first)
            rows.append((*feature[:4], result, _mean(margin, n), begin, *feature[7:12],
                         result*feature[3]//100, result*feature[1]//100, abs(result),
                         begin*feature[1]//100))
        return tuple(rows)


class Online(Live):
    """Reuse IX ticket validation, locking and canonical event representation.

    A single writer retains the current pin outside this object. The log stores
    actual predictions, never counterfactual votes from a withdrawn source.
    """
    def __init__(self, word, initial, sources, model, arm, beta, *, reuse=True):
        super().__init__(word, initial, sources, model)
        if type(arm) is not str or arm not in ARMS or type(reuse) is not bool:
            raise ValueError('invalid online mode')
        self._arm, self._beta, self._reuse = arm, vector(beta, 10), reuse
        self._invalidate()

    def _invalidate(self):
        self._cursor = 0
        self._known = []
        self._bank = None
        self._count = 0
        self._ratings = None
        self._prior = None

    def remove(self, key):
        with self._lock:
            if name(key) not in dict(self._sources):
                raise ValueError('unknown or removed source')
            self._sources = tuple(entry for entry in self._sources if entry[0] != key)
            self._invalidate()

    def _next(self):
        if not self._reuse:
            self._invalidate()
        if self._arm == 'fixed':
            if self._prior is None:
                own = Receiver(self._word, self._initial, self._sources).own
                rows = (normalized(own), *(normalized(row) for _, row in self._sources))
                self._prior = tuple(col[0]+4*sum(col[1:]) for col in zip(*rows, strict=True))
            return self._prior, Work()
        if self._arm == 'ix':
            # Keep the original batch control. It does not use the IF bank.
            return self._rebuild().compile(self._model), Work()

        while self._cursor < len(self._entries) and self._entries[self._cursor][1] != PENDING:
            event = _event(self._entries[self._cursor])
            self._cursor += 1
            if event[1] is not None:
                self._known.append(event)
        tail = [_event(e) for e in self._entries[self._cursor:] if e[1] != PENDING]
        rest = [item for item in tail if item[1] is not None]
        if self._arm == 'if':
            if self._prior is None:
                rows = tuple(row for _, row in self._sources)
                self._prior = normalized(fuse(self._initial, rows, self._beta))
            base = self._prior
        else:
            if self._ratings is None:
                self._ratings = _Ratings(Receiver(self._word, self._initial, self._sources))
            features = self._ratings.features(self._known, rest)
            item = Evidence(self._word, self._initial, self._sources, (), features)
            base = normalized(item.prior(item.credits(self._model.gates)))

        reset = 0
        if self._bank is None or self._bank.base != base:
            reset = self._count
            self._bank, self._count = _Bank.start(base), 0
        size = len(self._known)+len(rest)
        cost = Work(self._cursor+len(tail), size, len(rest), size-self._count, reset)
        for event in self._known[self._count:]:
            self._bank = self._bank.add(*event)
            self._count += 1
        view = self._bank
        for event in rest:
            view = view.add(*event)
        return view.weights(), cost

    def weights(self):
        with self._lock:
            return self._next()[0]

    def act(self, x):
        """Freeze one forecast and return the exact applied row and its work."""
        with self._lock:
            if not any(vector(x, len(self._initial[0][0]))) or x in self._seen:
                raise ValueError('zero or repeated live question')
            weights, work = self._next()
            decision = Decision(x, int(sumprod(weights, x) < 0))
            ticket = Ticket(self._word, len(self._entries), uuid4().hex, decision)
            self._entries.append((ticket, PENDING))
            self._seen.add(x)
            return ticket, weights, work

    def issue(self, x):
        return self.act(x)[0]

    def pack(self):
        return wire(('vw-online-1', self._arm, self._beta, self._reuse, json.loads(super().pack())))

    @classmethod
    def restore(cls, raw, expected):
        if type(raw) is not bytes or type(expected) is not str or pin(raw) != expected:
            raise ValueError('unexpected checkpoint revision')
        try:
            schema, arm, beta, reuse, body = json.loads(raw)
            if schema != 'vw-online-1':
                raise ValueError('unknown online schema')
            data = wire(body)
            live = Live.restore(data, pin(data))
            out = cls(live._word, live._initial, live._sources, live._model,
                      arm, tuple(beta), reuse=reuse)
            out._entries, out._seen = live._entries, live._seen
            if out.pack() != raw:
                raise ValueError('noncanonical online checkpoint')
            return out
        except (TypeError, ValueError, RecursionError, IndexError) as exc:
            raise ValueError('invalid online checkpoint') from exc
