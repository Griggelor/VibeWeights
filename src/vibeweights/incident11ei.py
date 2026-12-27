"""Bind a pair of reports to an exact school snapshot and resolved context.

The host supplies the current immutable gate and must install that same gate
on EventExpert. Rebuild the duet whenever the gate or school changes.
"""
from dataclasses import replace
from hashlib import sha256
import json

from .corroborate11dn import _name
from .intake11ec import Intake
from .observe11ee import ObservationGate
from .triad11du import Bound, Duet
from .world11eh import School


def incident(book: School, scope: str, reference: str, context: str) -> str:
    """Create an incident identifier before attributing reports or observations."""
    if type(book) is not School or _name(scope) != book.scope:
        raise ValueError('incompatible school scope')
    _name(reference)
    world, reason = book.router.route(context)
    if reason != 'selected':
        raise ValueError('unresolved incident context')
    fields = (scope, reference, context, world, sha256(book.pack()).hexdigest())
    return 'ei1.' + sha256(json.dumps(fields, separators=(',', ':')).encode()).hexdigest()


def combine(base: Bound, book: School, reference: str, context: str,
            texts: tuple, gate: ObservationGate) -> Duet:
    """Require a current independent observation. EventExpert checks direction."""
    if (type(base) is not Bound or type(gate) is not ObservationGate
            or gate.pair.incident != incident(book, gate.ledger.scope, reference, context)
            or not gate.accepts(texts)):
        raise ValueError('incompatible or unconfirmed report pair')
    model = book.bind(base.model, gate.ledger.scope, context)
    reader = replace(base, model=model, occupations=frozenset(book.terms))
    return Duet(Intake(reader), Intake(reader), texts, bound_gate=gate)
