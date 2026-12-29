"""Price a fallible third assessment. Only paid replies enter calibration."""
from contextlib import closing
from dataclasses import astuple, dataclass, replace
from fractions import Fraction
import sqlite3

from .assess11fa import encode, pin
from .reopen11fg import Event, Reliability, Timeline
from .tensor11cn import parse_json


@dataclass(frozen=True)
class Offer:
    names: tuple
    votes: tuple
    price: int

    def __post_init__(self):
        if (type(self.price) is not int or self.price not in (1, 2, 4)
                or type(self.names) is not tuple or len(self.names) != 2
                or any(type(n) is not str or not n or n == 'third' for n in self.names)
                or len(set(self.names)) != 2 or type(self.votes) is not tuple
                or len(self.votes) != 2
                or any(v is not None and type(v) is not bool for v in self.votes)):
            raise ValueError('invalid offer')

    def visible(self):
        return tuple((n, v) for n, v in zip(self.names, self.votes) if v is not None)


@dataclass(frozen=True)
class Estimate:
    # Probability of the original answer being correct, expected future uses,
    # availability of a third verdict, sensitivity and false positive rate.
    p: Fraction
    uses: Fraction
    available: Fraction
    hit: Fraction
    false_alarm: Fraction

    def margin(self, reply=None):
        right, wrong = self.p, 1 - self.p
        if reply is True:
            right *= self.hit
            wrong *= self.false_alarm
        elif reply is False:
            right *= 1 - self.hit
            wrong *= 1 - self.false_alarm
        elif reply is not None:
            raise ValueError('invalid reply')
        return right - 4 * wrong

    def gain(self):
        after = sum(max(0, self.margin(reply)) for reply in (True, False))
        return self.uses * self.available * (after - max(0, self.margin()))


def calibrate(batches, names):
    """One closed row = offer, resolved truth, uses, purchase, paid reply."""
    rows = [item for batch in batches[-4:] for item in batch]
    # Weak prior on initial assessments. With no observations of the paid
    # source start at 90% accuracy and 80% availability.
    counts = {n: [4, 1, 1, 4] for n in names}
    counts['third'] = [9, 1, 1, 9]
    right = uses = paid = replies = 0
    for offer, truth, n, bought, answer in rows:
        if (type(truth) is not bool or type(n) is not int or n < 0
                or type(bought) is not bool
                or (answer is not None and (not bought or type(answer) is not bool))):
            raise ValueError('invalid calibration')
        right += truth
        uses += n
        paid += bought
        replies += answer is not None
        for name, vote in (*offer.visible(), ('third', answer)):
            if name in counts and vote is not None:
                counts[name][2*truth + vote] += 1
    available = Fraction(4 + replies, 5 + paid)
    expected = Fraction(uses + 6, len(rows) + 1)

    def estimate(offer):
        if offer.names != names:
            raise ValueError('different sources')
        odds = Fraction(right + 1, len(rows) - right + 1)
        for name, vote in offer.visible():
            c = counts[name]
            odds *= Fraction(c[2 + vote] * sum(c[:2]), c[vote] * sum(c[2:]))
        c = counts['third']
        return Estimate(odds / (1 + odds), expected, available,
                        Fraction(c[3], sum(c[2:])), Fraction(c[1], sum(c[:2])))
    return estimate


def buy(offers, predictions, conflict=False):
    """Return indices only. No callback into the simulator during selection."""
    if len(offers) != len(predictions):
        raise ValueError('incomplete estimates')
    if conflict:
        order = [i for i, o in enumerate(offers) if set(o.votes) == {True, False}]
    else:
        rates = [p.gain() / o.price for p, o in zip(predictions, offers)]
        order = sorted((i for i, r in enumerate(rates) if r > 1),
                       key=lambda i: -rates[i])
    remaining = len(offers)
    chosen = set()
    for i in order:
        if offers[i].price <= remaining:
            remaining -= offers[i].price
            chosen.add(i)
    return chosen


class Journal:
    """One trusted SQLite file per closure. FG owns all event semantics.

    Checkpoints at powers of two bound total checkpoint payload by a geometric
    sum. They are accelerators only. A complete log can replace a missing one.
    """
    def __init__(self, path, basis, policy):
        if type(basis) is not Timeline or basis.events or type(policy) is not Reliability:
            raise ValueError('expected empty timeline and fixed assessment')
        self.path, self.basis, self.policy = path, basis, policy
        self.key = pin(encode([pin(basis.pack()), astuple(policy)]))

    def connect(self):
        return sqlite3.connect(self.path, timeout=5)

    def create(self):
        with closing(self.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE head (binding TEXT, rev INTEGER, tip TEXT)')
            db.execute('CREATE TABLE events (rev INTEGER PRIMARY KEY, body BLOB NOT NULL)')
            db.execute('CREATE TABLE checkpoints (rev INTEGER PRIMARY KEY, body BLOB NOT NULL)')
            db.execute('INSERT INTO head VALUES (?,0,?)', (self.key, pin(self.basis.pack())))
            db.execute('INSERT INTO checkpoints VALUES (0,?)', (self.basis.pack(),))
            return self._read(db)

    def _read(self, db):
        heads = db.execute('SELECT binding, rev, tip FROM head').fetchall()
        if len(heads) != 1 or heads[0][0] != self.key:
            raise ValueError('wrong journal binding')
        _, rev, tip = heads[0]
        if type(rev) is not int or rev < 0:
            raise ValueError('invalid head')
        row = db.execute('SELECT rev,body FROM checkpoints WHERE rev<=? '
                         'ORDER BY rev DESC LIMIT 1', (rev,)).fetchone()
        base = self.basis
        if row:
            # The authority for this prefix is the final tip checked below.
            base = self.basis.restore(row[1], pin(row[1]))
            if base.revision != row[0]:
                raise ValueError('invalid checkpoint')
        events = list(base.events)
        for index, raw in db.execute('SELECT rev,body FROM events WHERE rev>? '
                                     'AND rev<=? ORDER BY rev', (base.revision, rev)):
            parts = parse_json(raw).get('e')
            if (index != len(events) + 1 or type(parts) is not list
                    or len(parts) != 5 or encode({'e': parts}) != raw):
                raise ValueError('invalid log')
            events.append(Event(*parts))
        result = replace(base, events=tuple(events))
        if result.revision != rev or pin(result.pack()) != tip:
            raise ValueError('unconfirmed state')
        return result

    def read(self):
        with closing(self.connect()) as db, db:
            db.execute('BEGIN')
            return self._read(db)

    def ask(self, parent, scope, text, cue):
        return self.read().ask(parent, self.policy, scope, text, cue)

    def append(self, previous, event):
        with closing(self.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            current = self._read(db)
            if type(previous) is not Timeline or previous != current:
                raise ValueError('stale host anchor')
            child = current.advance(current.revision, event)
            self.policy.hold(child)
            n = child.revision
            body = encode({'e': astuple(event)})
            db.execute('INSERT INTO events VALUES (?,?)', (n, body))
            if db.execute('SELECT body FROM events WHERE rev=?', (n,)).fetchone() != (body,):
                raise ValueError('missing event')
            if not n & (n - 1):
                db.execute('INSERT INTO checkpoints VALUES (?,?)', (n, child.pack()))
            db.execute('UPDATE head SET rev=?,tip=?', (n, pin(child.pack())))
            if self._read(db) != child:
                raise ValueError('publication failed')
            return child
