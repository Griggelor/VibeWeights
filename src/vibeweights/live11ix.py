"""One local activity. Admit feedback by the original action, even after removal."""
from dataclasses import dataclass
import json
from threading import Lock
from uuid import uuid4

from .source11is import Model, Receiver
from .specialists11gh import dot, name, pin, vector, wire
from .transfer11gz import Decision

PENDING = 'pending'
CLOSED = ('missing', 'correct', 'wrong')


@dataclass(frozen=True, slots=True)
class Ticket:
    word: str
    number: int
    token: str
    choice: Decision

    def __post_init__(self):
        name(self.word)
        if (type(self.number) is not int or self.number < 0
                or type(self.token) is not str or len(self.token) != 32
                or any(c not in '0123456789abcdef' for c in self.token)
                or type(self.choice) is not Decision):
            raise ValueError('invalid live ticket')


class Live:
    """Paid history in issue order. No pending target enters weight formation.

    The caller owns the current checkpoint pin and serializes persistent writes.
    Ticket tokens are correlation identifiers, not proof of the sender.
    """
    def __init__(self, word, initial, sources, model):
        seed = Receiver(word, initial, sources)
        if type(model) is not Model:
            raise ValueError('missing live calibration')
        self._word = seed.word
        self._initial = seed.initial
        self._sources = seed.sources
        self._model = model
        self._entries = []
        self._seen = {x for x, _ in initial}
        self._lock = Lock()

    def _rebuild(self):
        # Re-evaluate the *reference* panel for today's source set. Reconstruct
        # labels only from the actual historical action and its own outcome.
        receiver = Receiver(self._word, self._initial, self._sources)
        for ticket, outcome in self._entries:
            if outcome == PENDING:
                continue
            action = ticket.choice
            ref = receiver.issue(action.feature)
            success = None
            if outcome != 'missing':
                y = action.observe(outcome == 'correct')[1]
                success = ref.chosen.answer == int(y < 0)
            receiver.settle(ref, success)
        return receiver.evidence()

    def evidence(self):
        with self._lock:
            return self._rebuild()

    def weights(self):
        with self._lock:
            return self._rebuild().compile(self._model)

    def issue(self, x):
        with self._lock:
            if not any(vector(x, len(self._initial[0][0]))) or x in self._seen:
                raise ValueError('zero or repeated live question')
            weights = self._rebuild().compile(self._model)
            chosen = Decision(x, int(dot(weights, x) < 0))
            ticket = Ticket(self._word, len(self._entries), uuid4().hex, chosen)
            self._entries.append((ticket, PENDING))
            self._seen.add(x)
            return ticket

    def pending(self):
        with self._lock:
            return tuple(t for t, outcome in self._entries if outcome == PENDING)

    def settle(self, ticket, success):
        with self._lock:
            if (type(ticket) is not Ticket or ticket.number >= len(self._entries)
                    or self._entries[ticket.number] != (ticket, PENDING)
                    or (success is not None and type(success) is not bool)):
                raise ValueError('unknown, consumed or invalid live feedback')
            status = 'missing' if success is None else 'correct' if success else 'wrong'
            self._entries[ticket.number] = (ticket, status)

    def remove(self, key):
        with self._lock:
            if name(key) not in dict(self._sources):
                raise ValueError('unknown or removed source')
            self._sources = tuple(entry for entry in self._sources if entry[0] != key)
            # No derived weights or source-specific comparison logs survive.

    def pack(self):
        with self._lock:
            records = [(t.token, t.choice.feature, t.choice.answer, status)
                       for t, status in self._entries]
            return wire(('vw-live-1', self._word, self._initial, self._sources,
                         self._model.gates, self._model.motion, records))

    @classmethod
    def restore(cls, raw, expected):
        if type(raw) is not bytes or type(expected) is not str or pin(raw) != expected:
            raise ValueError('unexpected checkpoint revision')
        try:
            schema, word, history, offered, gates, motion, entries = json.loads(raw)
            if schema != 'vw-live-1':
                raise ValueError('unknown checkpoint format')
            initial = tuple((tuple(x), y) for x, y in history)
            sources = tuple((key, tuple(row)) for key, row in offered)
            live = cls(word, initial, sources, Model(tuple(gates), tuple(motion)))
            tokens = set()
            for i, (token, pattern, bit, status) in enumerate(entries):
                x = tuple(pattern)
                t = Ticket(word, i, token, Decision(x, bit))
                if (status not in (PENDING, *CLOSED) or token in tokens or x in live._seen
                        or not any(vector(x, len(initial[0][0])))):
                    raise ValueError('invalid checkpoint history')
                live._entries.append((t, status))
                tokens.add(token)
                live._seen.add(x)
            if live.pack() != raw:
                raise ValueError('noncanonical checkpoint')
            return live
        except (TypeError, ValueError, RecursionError) as exc:
            raise ValueError('malformed live checkpoint') from exc
