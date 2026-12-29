"""One transaction for GI jurisdiction and the outstanding orders of a GV receiver."""
from contextlib import closing
from dataclasses import astuple
import json

from .advice11gf import Card, Model
from .assess11fa import encode, pin
from .groups11gv import Cohort
from .journal11gi import Entry, Journal
from .signals11gr import card_data


def stamp(value):
    return pin(encode(value))


def counts(n):
    """Effective sufficient statistics, serialized independently of dictionary order."""
    return ([n[(x, y), risk, valid] for risk in (False, True)
             for x in (-1, 0, 1) for y in (-1, 0, 1)
             for valid in (False, True)],
            [n['reply', risk, a, valid, v] for risk in (False, True)
             for a in (1, 2) for valid in (False, True) for v in (-1, 0, 1)],
            [n['paid', risk, a, valid] for risk in (False, True)
             for a in (1, 2) for valid in (False, True)],
            [n[k, hot] for k in ('usage', 'cases') for hot in (False, True)],
            [n['all'], n['visible']])


class Receiver:
    """A replayable local receiver. The database, not a caller's snapshot, authorizes a write."""
    def __init__(self, initial, prior):
        if len(initial.slots) != 2 or type(prior) is not Model or prior.blind:
            raise ValueError('need two GI scopes and a visible prior')
        self.gi = initial
        self.tip = stamp(['gx-1', initial.tip, counts(prior.counts)])
        self.groups = Cohort(prior, groups=(0, 1))
        for k in range(2):
            self.groups.replace(k, initial.token(k))
        self.pending = ()
        self.turn = self.spent = self.learned = self.dropped = 0

    def snapshot(self):
        members = []
        for k, agent in sorted(self.groups.agents.items()):
            members.append([k, agent.owner, agent.turn, self.groups.booked[k],
                            counts(agent.all), list(map(counts, agent.recent)), agent.losses,
                            [t.key for t in agent.pending]])
        return [self.tip, self.gi.tip, self.turn, self.spent, self.learned, self.dropped,
                stamp([members, self.pending])]

    def command(self, kind, payload):
        return encode([self.tip, kind, payload])

    def plan(self, labels, cards):
        if len(self.pending) >= 2 or type(cards) is not tuple or len(cards) != 12:
            raise ValueError('settle outstanding charges or provide twelve questions')
        return self.groups.plan(labels, cards)

    def order(self, labels, cards, replies):
        plan, probe = self.plan(labels, cards)
        stamps = [(k, self.gi.token(k)) for k in sorted(self.groups.agents)]
        return self.command('order', [self.turn, stamps, labels, list(map(card_data, cards)),
                                      plan, probe, replies])

    def _order(self, data, raw):
        _, _, groups, questions, plan, slot, replies = data
        labels = tuple(groups)
        cards = tuple(Card(tuple(v), *args) for v, *args in questions)
        if raw != self.order(labels, cards, replies):
            raise ValueError('changed order, scope or period')
        tickets, flags = self.groups.issue(labels, cards, tuple(plan), tuple(replies), binding=self.tip)
        due = tuple((k, ticket.key, self.gi.token(k), len(ticket.rows))
                    for k, ticket in sorted(tickets.items()))
        fee = sum(c.price(a) for c, a in zip(cards, plan, strict=True))
        self.pending += ((self.turn, due),)
        self.turn += 1
        self.spent += fee
        return [plan, slot, replies, flags, fee, due]

    def _settle(self, data):
        turn, rows = data
        if (len(self.pending) != 2 or type(turn) is not int or turn != self.pending[0][0]
                or type(rows) is not list):
            raise ValueError('premature or duplicate settlement')
        accepted, discarded = {}, 0
        for cell, (k, key, token, n) in zip(rows, self.pending[0][1], strict=True):
            if type(cell) is not list or len(cell) != 4 or encode(cell[:3]) != encode([k, key, token]):
                raise ValueError('foreign ticket')
            report = cell[3]
            if token != self.gi.token(k):
                if report is not None:
                    raise ValueError('expired authority')
                discarded += n
                continue
            if (type(report) is not list or len(report) != n
                    or any(type(r) is not list or len(r) != 2 for r in report)):
                raise ValueError('missing current feedback')
            accepted[k] = (key, tuple(map(tuple, report)))
        self.groups.settle(accepted)
        self.dropped += discarded
        self.learned += 12-discarded
        self.pending = self.pending[1:]
        return [12-discarded, discarded]

    def _authority(self, data):
        item = Entry(*data)
        child = self.gi.advance(item)
        for k, (owner, _, _) in enumerate(child.slots):
            if self.gi.token(k) != child.token(k):
                self.groups.replace(k, child.token(k) if owner else None)
        self.gi = child
        return astuple(item)

    def apply(self, raw):
        """Apply one canonical publication or reject before changing any local group."""
        if type(raw) is not bytes:
            raise ValueError('invalid command format')
        try:
            previous, kind, data = json.loads(raw)
            if (type(data) is not list or raw != self.command(kind, data)
                    or previous != self.tip):
                raise ValueError('wrong revision or payload')
            if kind == 'order':
                result = self._order(data, raw)
            elif kind == 'settle':
                result = self._settle(data)
            elif kind == 'authority':
                result = self._authority(data)
            else:
                raise ValueError('unknown transition')
        except (TypeError, IndexError, KeyError) as err:
            raise ValueError('malformed transition') from err
        self.tip = pin(raw)
        return [kind, result, self.snapshot()]


class Ledger:
    """GI retains its actual read path. All writers must use this composite journal."""
    def __init__(self, journal, prior):
        if not isinstance(journal, Journal):
            raise ValueError('a GI journal is required')
        self.host = journal
        self.prior = prior

    def new(self):
        return Receiver(self.host.initial, self.prior)

    def create(self):
        state = self.new()
        with closing(self.host.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE head(id INTEGER PRIMARY KEY CHECK(id=1), revision INTEGER, tip TEXT)')
            db.execute('CREATE TABLE events(seq INTEGER PRIMARY KEY, body BLOB NOT NULL)')
            db.execute('INSERT INTO head VALUES (1,0,?)', (state.gi.tip,))
            db.execute('CREATE TABLE ledger(seq INTEGER PRIMARY KEY, body BLOB NOT NULL)')
            db.execute('CREATE TABLE receipt(id INTEGER PRIMARY KEY CHECK(id=1), revision INTEGER,'
                       ' tip TEXT, spent INTEGER, evidence TEXT)')
            db.execute('INSERT INTO receipt VALUES (1,0,?,0,?)', (state.tip, stamp(state.snapshot())))
            return self._read(db)[0]

    def _read(self, db):
        state = self.new()
        revision = 0
        for seq, raw in db.execute('SELECT seq,body FROM ledger ORDER BY seq'):
            revision += 1
            if seq != revision:
                raise ValueError('missing event')
            state.apply(raw)
        expected = (1, revision, state.tip, state.spent, stamp(state.snapshot()))
        if (db.execute('SELECT * FROM receipt').fetchall() != [expected]
                or self.host._read(db) != state.gi):
            raise ValueError('unconfirmed publication')
        return state, revision

    def read(self):
        with closing(self.host.connect()) as db, db:
            db.execute('BEGIN')
            return self._read(db)[0]

    def publish(self, raw):
        with closing(self.host.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            current, revision = self._read(db)
            result = current.apply(raw)
            if result[0] == 'authority':
                n = len(current.gi.used)
                db.execute('INSERT INTO events VALUES(?, ?)', (n, encode(result[1])))
                db.execute('UPDATE head SET revision=?, tip=? WHERE id=1', (n, current.gi.tip))
            db.execute('INSERT INTO ledger VALUES (?,?)', (revision+1, raw))
            db.execute('UPDATE receipt SET revision=?, tip=?, spent=?, evidence=? WHERE id=1',
                       (revision+1, current.tip, current.spent, stamp(result[2])))
            if self._read(db)[0].snapshot() != result[2]:
                raise ValueError('incomplete publication')
            return result
