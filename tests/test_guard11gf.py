"""Independent GF value and GI authoritative replay checks."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from fractions import Fraction
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest import TestCase

from scripts import advice11gf as gf, journal11gi as gi
from vibeweights.advice11gf import Card, Model, allocation
from vibeweights.journal11gi import Entry, Journal


class Quotes(TestCase):
    def setUp(self):
        self.card = Card((1, -1), False, True, 1, 1, True)

    def test_refusal_is_the_zero_reference_never_a_paid_option(self):
        self.assertEqual(Model().gain(self.card, 0), 0)
        for greedy, row in product((False, True), ([(0, 1)], [(1, 2), (1, 3)], [(2, True)])):
            with self.assertRaises(ValueError):
                allocation([self.card], [row], greedy)

    def test_reject_invalid_settlements_in_evaluation_too(self):
        for truth, uses in ((True, -1), (2, 1), (1, 0), (False, True)):
            with self.assertRaises(ValueError):
                gf.score([(self.card, 1, 0, truth, uses)], Model(), 'learned')

    def test_exact_gain_from_observed_contingencies_and_missing_reply(self):
        c = self.card
        # Ten valid entries with 9 positive, one absent. Two invalid
        # entries with negative replies. Initial release fails the 4:1 test.
        rows = ([(c, 2, 1, True, 6)]*9+[(c, 2, 0, True, 6)]+[(c, 2, -1, False, 6)]*2)
        model = Model.fit(rows)
        self.assertEqual([model.release(c, 2, r) for r in (-1, 0, 1)], [False, False, True])
        # The smoothed positive channel is P(ok)*P(+|ok) - 4*P(bad)*P(+|bad).
        positive = Fraction(11, 14)*Fraction(10, 13)-4*Fraction(3, 14)*Fraction(1, 5)
        self.assertEqual(model.gain(c, 2), round(3*positive*10**6)-10**6)
        for uses in range(12):
            with_reply = gf.score([(c, 2, 1, True, uses)], model, 'learned')
            missing = gf.score([(c, 2, 0, True, uses)], model, 'learned')
            self.assertEqual(with_reply, [(uses+1)//2, 0, uses//2, 1, 0, 1, 0, 1, (uses+1)//2, 0])
            self.assertEqual(missing, [0, 0, uses, 1, 0, 1, 1, 1, 0, 0])

    def test_public_plan_matches_enumeration_at_each_ceiling(self):
        model = Model.fit(gf.calibration())
        cards = gf.batch(1032)[0][:6]
        alternatives = []
        for plan in product(*(range(3 if c.own else 2) for c in cards)):
            cost = sum((0, c.third, c.own)[a] for c, a in zip(cards, plan))
            value = sum(model.gain(c, a) for c, a in zip(cards, plan))
            alternatives.append((plan, value, -cost))
        for ceiling in range(7):
            expected = max((value, price) for _, value, price in alternatives if -price <= ceiling)
            actual = model.plan(cards, limit=ceiling)
            self.assertIn((actual, *expected), alternatives)


class Publication(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.parent, state, _ = gi.fg.fa.history('stable', 1100)
        cases = gi.fg.notices(1100, 'routine', self.parent, state)[:2]
        bases = tuple(gi.fg.open_case(self.parent, c) for c in cases)
        self.clients = [Journal(Path(temp.name)/'host.db', bases, gi.policies()) for _ in range(2)]
        self.args = (self.parent, gi.ep.SCOPE, gi.ep.ROOTS[cases[0].world], cases[0].cue)
        self.original = self.clients[0].create()

    def test_two_writers_one_revision(self):
        barrier = Barrier(2)

        def publish(k):
            item = Entry('report', 0, self.original.token(0), 11, 'first', f'claim{k}', bool(k))
            barrier.wait(timeout=5)
            try:
                return self.clients[k].append(self.original.tip, item)
            except ValueError as exc:
                self.assertIn('stale host anchor', str(exc))
                return None

        with ThreadPoolExecutor(2) as pool:
            states = list(pool.map(publish, (0, 1)))
        winner, = [v for v in states if v is not None]
        self.assertEqual(len(winner.used), 1)
        self.assertEqual([c.read() for c in self.clients], [winner, winner])

    def test_rebinding_identical_name_does_not_restore_stale_permission(self):
        owner, reader = self.clients
        first = Entry('report', 0, self.original.token(0), 11, 'first', 'ok', True)
        current = owner.append(self.original.tip, first)
        self.assertIsNotNone(reader.ask(*self.args).answer)
        pending = Entry('report', 0, current.token(0), 40, 'first', 'late', True)
        for kind, tick in (('revoke', 12), ('transfer', 13)):
            event = Entry(kind, 0, current.token(0), tick, 'first', kind)
            current = owner.append(current.tip, event)
            self.assertIsNone(reader.ask(*self.args).answer)
        with self.assertRaises(ValueError):
            reader.append(current.tip, pending)
        self.assertEqual(reader.read(), current)
        self.assertEqual(current.token(1), self.original.token(1))
        fresh = Entry('report', 0, current.token(0), 14, 'first', 'new', True)
        owner.append(current.tip, fresh)
        self.assertIsNotNone(reader.ask(*self.args).answer)
        # Leave event count and sequence unchanged but substitute an earlier valid event.
        with closing(owner.connect()) as db, db:
            db.execute('UPDATE events SET body=(SELECT body FROM events WHERE seq=1) WHERE seq=4')
        with self.assertRaises(ValueError):
            reader.ask(*self.args)
