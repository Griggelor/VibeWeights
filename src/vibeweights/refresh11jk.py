"""Causal refresh of the IS prior. IF keeps learning between refreshes."""
import json
from math import sumprod
from threading import RLock
from typing import NamedTuple

from .choice11ht import fuse
from .live11ix import Live, PENDING
from .online11je import Online, _Bank, _Ratings, _event
from .source11is import Evidence, Receiver
from .specialists11gh import normalized, pin, vector, wire

ARMS = ('if', 'gate_if', 'frozen', 'four', 'double', 'conflict', 'learned')


class Work(NamedTuple):
    known: int
    projected: int
    ratings: int
    changed: int
    context: int


def context(sources, events):
    if not sources or not events:
        return -1
    x, y = events[-1]
    hits = sum((sumprod(row, x) < 0) == (y < 0) for _, row in sources)
    return 3*int(len(events) > 4) + (0 if not hits else 1 if hits == len(sources) else 2)


def learn(counts):
    """For each state record wins, losses and ties on reported outcomes."""
    if type(counts) is not tuple or len(counts) != 6:
        raise ValueError('missing states')
    if any(min(vector(row, 3)) < 0 for row in counts):
        raise ValueError('negative count')
    return tuple(int(win > loss) for win, loss, _ in counts)


class Refresh(Online):
    """The selected evidence belongs to the last action. A preview never commits it.

    Only the writer holding the current revision pin may persist a new revision.
    Derived IF state can be discarded. Settled observations remain immutable.
    """
    def __init__(self, word, initial, sources, model, arm, beta, policy, *, reuse=True):
        if type(arm) is not str or arm not in ARMS or any(v not in (0, 1) for v in vector(policy, 6)):
            raise ValueError('invalid refresh policy')
        super().__init__(word, initial, sources, model, 'if', beta, reuse=reuse)
        self._lock = RLock()
        self._arm, self._policy = arm, policy

    def _invalidate(self):
        super()._invalidate()
        self._at = None
        self._used = ()

    def _due(self, n, state):
        if self._arm == 'if' or not self._sources:
            return False
        if self._at is None:
            return True
        old = len(self._at)
        if self._arm == 'gate_if':
            return n > old
        if self._arm == 'four':
            return n >= old+4
        if n < max(1, 2*old):
            return False
        return (self._arm == 'double' or (self._arm == 'conflict' and state % 3 == 2)
                or (self._arm == 'learned' and self._policy[state] == 1))

    def _base(self, events):
        if self._arm == 'if':
            rows = tuple(row for _, row in self._sources)
            return normalized(fuse(self._initial, rows, self._beta))
        ratings = _Ratings(Receiver(self._word, self._initial, self._sources))
        features = ratings.features(events, ())
        item = Evidence(self._word, self._initial, self._sources, (), features)
        return normalized(item.prior(item.credits(self._model.gates)))

    def _next(self, commit=True):
        ids = tuple(j for j, (_, s) in enumerate(self._entries) if s not in (PENDING, 'missing'))
        events = tuple(_event(self._entries[j]) for j in ids)
        n = len(ids)
        state = context(self._sources, events)
        due = self._due(n, state)
        prior = self._prior
        if due or prior is None:
            prior = self._base(events)
        elif not self._reuse:
            prior = self._base(tuple(_event(self._entries[j]) for j in self._at or ()))
        changed = int(self._prior is not None and prior != self._prior)
        # Reuse even behind a hole only while the whole previously applied
        # sequence is still a prefix. A late insertion breaks this equality.
        if (self._reuse and self._bank is not None and self._bank.base == prior
                and ids[:len(self._used)] == self._used):
            bank, offset = self._bank, len(self._used)
        else:
            bank, offset = _Bank.start(prior), 0
        for event in events[offset:]:
            bank = bank.add(*event)
        if commit:
            if due:
                self._at = ids
            self._bank, self._prior, self._used = bank, prior, ids
        return bank.weights(), Work(n, n-offset, int(due), changed, state)

    def weights(self):
        with self._lock:
            return self._next(False)[0]

    def pack(self):
        with self._lock:
            return wire(('vw-refresh-1', self._arm, self._beta, self._policy,
                         self._reuse, self._at, json.loads(Live.pack(self))))

    @classmethod
    def restore(cls, raw, expected):
        if type(raw) is not bytes or type(expected) is not str or pin(raw) != expected:
            raise ValueError('unexpected checkpoint revision')
        try:
            schema, arm, beta, policy, reuse, at, body = json.loads(raw)
            if schema != 'vw-refresh-1':
                raise ValueError('unknown refresh schema')
            data = wire(body)
            live = Live.restore(data, pin(data))
            out = cls(live._word, live._initial, live._sources, live._model,
                      arm, tuple(beta), tuple(policy), reuse=reuse)
            out._entries, out._seen = live._entries, live._seen
            if at is not None:
                if (arm == 'if' or not out._sources or not out._entries
                        or type(at) is not list or any(type(i) is not int or i < 0
                        or i >= len(out._entries)-1 or out._entries[i][1] in (PENDING, 'missing')
                        for i in at) or sorted(set(at)) != at):
                    raise ValueError('invalid assessment history')
                out._at = tuple(at)
                out._prior = out._base(tuple(_event(out._entries[j]) for j in at))
            if out.pack() != raw:
                raise ValueError('noncanonical refresh checkpoint')
            return out
        except (ValueError, TypeError, IndexError, RecursionError) as exc:
            raise ValueError('invalid refresh checkpoint') from exc
