"""Replay a fixed curriculum on the GX writer with revocable local reservations."""
from dataclasses import astuple
import json

from .assess11fa import encode, pin
from .journal11gi import Entry
from .ledger11gx import Ledger, stamp


def validate(rows):
    if (type(rows) is not tuple or not rows or any(
            type(row) is not tuple or len(row) != 6 for row in rows)):
        raise ValueError('incomplete syllabus')
    seen = set()
    for name, bought, fee, score, slot, item in rows:
        if (type(name) is not str or not name or name in seen or type(bought) is not bool
                or type(fee) is not int or fee not in (0, 1, 2) or bought != (fee > 0)
                or type(score) is not int or not 0 <= score <= 40
                or type(slot) is not int or slot not in (0, 1)
                or type(item) is not str or not item):
            raise ValueError('invalid or duplicate lesson')
        seen.add(name)
    return rows


class Register:
    """Only the next item may be reserved. Charge survives revocation, learning does not."""

    def __init__(self, gi, rows):
        if len(gi.slots) != 2:
            raise ValueError('need two authorities')
        self.rows = validate(rows)
        self.gi = gi
        self.tip = stamp(['ho-1', gi.tip, rows])
        self.held = None
        self.due = ()
        self.cursor = self.spent = self.scored = self.expired = 0
        self.credits = [0, 0]

    def snapshot(self):
        return [self.tip, self.gi.tip, self.cursor, self.spent, self.scored, self.expired,
                self.credits.copy(), stamp([self.held, self.due])]

    def command(self, kind, data):
        return encode([self.tip, kind, data])

    def reserve(self):
        if self.cursor >= len(self.rows) or self.held is not None or len(self.due) > 2:
            raise ValueError('not ready for another reservation')
        key, _, fee, _, k, identity = self.rows[self.cursor]
        if self.gi.slots[k][0] is None:
            raise ValueError('no active owner')
        return self.command('reserve', [key, identity, k, self.gi.token(k), fee])

    def pay(self):
        if self.held is None:
            raise ValueError('no reservation')
        return self.command('pay', self.held)

    def settle(self):
        if not self.due or len(self.due) <= 2 and self.cursor < len(self.rows):
            raise ValueError('not due yet')
        n, token = self.due[0]
        key, _, _, score, k, identity = self.rows[n]
        return self.command('result', [key, identity, token,
                                       score if token == self.gi.token(k) else None])

    def _handover(self, data):
        try:
            event = Entry(*data)
        except TypeError as exc:
            raise ValueError('malformed handover') from exc
        if event.kind not in ('transfer', 'revoke') or encode(astuple(event)) != encode(data):
            raise ValueError('not a canonical handover')
        child = self.gi.advance(event)
        if self.held and self.held[2] == event.slot:
            self.held = None
        self.credits[event.slot] = 0
        self.gi = child

    def apply(self, raw):
        if type(raw) is not bytes:
            raise ValueError('expected canonical bytes')
        body = json.loads(raw)
        if (type(body) is not list or len(body) != 3 or type(body[2]) is not list
                or body[0] != self.tip or encode(body) != raw):
            raise ValueError('stale or malformed publication')
        _, kind, data = body
        if kind == 'authority':
            self._handover(data)
        elif kind == 'reserve' and raw == self.reserve():
            self.held = tuple(data)
        elif kind == 'pay' and raw == self.pay():
            self.spent += data[4]
            self.due += ((self.cursor, data[3]),)
            self.cursor += 1
            self.held = None
        elif kind == 'result' and raw == self.settle():
            index, _ = self.due[0]
            self.due = self.due[1:]
            if data[3] is None:
                self.expired += 1
            else:
                self.scored += 1
                self.credits[self.rows[index][4]] += data[3]
        else:
            raise ValueError('unexpected lesson, charge or result')
        self.tip = pin(raw)
        return [kind, data, self.snapshot()]


class SchoolLedger(Ledger):
    """Reuse the GX transaction, replay boundary and separate GI readback."""

    def __init__(self, host, rows):
        super().__init__(host, validate(rows))

    def new(self):
        return Register(self.host.initial, self.prior)
