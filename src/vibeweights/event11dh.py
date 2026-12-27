"""Opt-in observation expert. Only the host's validator can publish a conclusion."""
from dataclasses import dataclass
import json
import re
from typing import TYPE_CHECKING

import numpy as np

from . import certain11dh
from .concord11ds import PairGate
from .observe11ee import ObservationGate
from .environment import Signal, identifier
from .feedback11dh import Book
from .open11df import Case, _verb
from .roles11dg import RoleReader
from .tensor11cn import parse_json

if TYPE_CHECKING:
    from .assurance11do import Guarded
    from .triad11du import Bound, Duet
    from .intake11ec import Intake


# DG2 supplies positive observations only. These overt operators can invalidate
# that assumption even if exactly one candidate verb survives. This screen is
# deliberately incomplete and cannot certify arbitrary English as factual.
_OPERATORS = frozenset("""
    no not never neither nor nobody nothing without hardly barely scarcely rarely seldom
    if unless whether suppose supposing imagine assuming perhaps maybe possibly probably
    could may might would should will
""".split())


def request(scope, rules, negative, texts):
    """One scope-bound, canonical ASCII request for the numerical Environment."""
    identifier(scope)
    Case(rules, (), negative)
    if (type(texts) is not tuple or not 1 <= len(texts) <= 3
            or any(type(t) is not str or not re.fullmatch('[A-Za-z]+( [A-Za-z]+)*', t)
                   for t in texts)):
        raise ValueError('expected one to three English observations')
    payload = dict(scope=scope, rules=rules, negative=negative, texts=texts)
    raw = json.dumps(payload, sort_keys=True, separators=(',', ':')).encode('ascii')
    return (Signal(scope, 'dh.request', tuple(raw)),)


@dataclass(frozen=True, slots=True, eq=False)
class EventExpert:
    instance: str
    scope: str
    reader: RoleReader
    counts: np.ndarray
    book: Book
    observer: "Guarded | Bound | Duet | Intake | None" = None
    gate: PairGate | ObservationGate | None = None

    def __post_init__(self):
        identifier(self.instance)
        identifier(self.scope)
        if (not isinstance(self.book, Book) or self.book.scope != self.scope
                or not isinstance(self.reader, RoleReader) or type(self.counts) is not np.ndarray
                or self.counts.shape != (32, 4) or self.counts.dtype != np.dtype('<u4')):
            raise ValueError('incompatible role reader, learned head or testimony scope')
        if self.gate is not None and (type(self.gate) not in (PairGate, ObservationGate)
                                      or self.gate.ledger.scope != self.scope):
            raise ValueError('invalid report gate or mismatched scope')
        if type(self.gate) is ObservationGate:
            from .triad11du import Duet
            if type(self.observer) is not Duet:
                raise ValueError('observation requires two incident-bound readers')
        if self.observer is not None:
            from .assurance11do import Guarded
            from .triad11du import Bound, Duet
            from .intake11ec import Intake
            if type(self.observer) not in (Guarded, Bound, Duet, Intake) or self.observer.reader.roles != self.reader:
                raise ValueError('observer must use the installed role reader')
            if type(self.observer) is Duet:
                if self.gate is None:
                    raise ValueError('two readers require incident binding')
                if self.observer.bound_gate is not None and self.observer.bound_gate is not self.gate:
                    raise ValueError('intake readers require the original observation gate')
        # A later edit to a training table cannot silently change an installed expert.
        frozen = np.frombuffer(self.counts.tobytes(), '<u4').reshape(32, 4)
        object.__setattr__(self, 'counts', frozen)

    @property
    def id(self):
        return self.instance

    def _pending(self, snapshot):
        signals = [s for s in snapshot if isinstance(s, Signal) and s.scope == self.scope
                   and s.topic in ('dh.request', 'dh.conclusion')]
        if len(signals) != 1 or signals[0].topic != 'dh.request':
            return None
        values = signals[0].values
        if any(type(v) is not int or not 0 <= v < 128 for v in values):
            return None
        try:
            data = parse_json(bytes(values))
            rules = tuple(tuple(row) for row in data['rules'])
            negative, texts = data['negative'], tuple(data['texts'])
            if request(self.scope, rules, negative, texts) != tuple(signals):
                return None
        except (ValueError, KeyError, TypeError, RecursionError):
            return None
        return rules, negative, texts

    def relevant(self, snapshot):
        return self._pending(snapshot) is not None

    def forward(self, snapshot):
        # Environment may probe inactive experts. Always repeat the scope check.
        pending = self._pending(snapshot)
        if pending is None:
            return ()
        rules, negative, texts = pending
        if self.gate is not None and not self.gate.accepts(texts):
            return ()
        if self.observer is not None:
            from .triad11du import Duet
            if type(self.observer) is Duet and self.observer.texts != texts:
                return ()
        names = tuple(sorted((rules[0][0], rules[0][2])))
        reader = self.reader if self.observer is None else self.observer
        facts = tuple(reader.discover(text, names) for text in texts)
        if (any(f is None or not _verb(f[1]) for f in facts)
                or any(w.lower() in _OPERATORS for t in texts for w in t.split() if w not in names)):
            return ()
        if self.gate is not None:
            if facts[0] != facts[1]:
                return ()
            if type(self.gate) is ObservationGate and not self.gate.supports(facts[0]):
                return ()
            facts = facts[:1]
        case = Case(rules, facts, negative)
        evidence = {}
        for word in sorted({f[1] for f in facts}):
            for _, verb, _, _ in rules:
                if verb != word:
                    verdict = self.book.resolve((verb, word))
                    if verdict is not None:
                        evidence[verb, word] = verdict
        answer = certain11dh.decide(case, self.counts, evidence)
        if answer is None:
            return ()
        return (Signal(self.scope, 'dh.conclusion', (answer,)),)
