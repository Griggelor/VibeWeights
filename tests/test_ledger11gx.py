"""Concurrent charging, scope retirement, batch atomicity and real interruption."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import astuple
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest import TestCase

from scripts import ledger11gx as lab
from vibeweights.advice11gf import Model
from vibeweights.assess11fa import encode
from vibeweights.groups11gv import cells
from vibeweights.journal11gi import Entry, Journal
from vibeweights.ledger11gx import Ledger


class Receipts(TestCase):
    @classmethod
    def setUpClass(cls):
        fg = lab.gi.fg
        council, state, _ = fg.fa.history('stable', 1288)
        cases = fg.notices(1288, 'routine', council, state)[:2]
        cls.bases = tuple(fg.open_case(council, c) for c in cases)
        cls.prior = Model.fit(lab.gf.calibration())
        cls.policies = lab.gi.policies()

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        host = Journal(self.directory/'db', self.bases, self.policies)
        self.db = Ledger(host, self.prior)
        self.db.create()

    @staticmethod
    def prepare(current):
        labels, cards, suppliers, feedback = lab.batch(1288, current.turn, True)
        plan, _ = current.plan(labels, cards)
        replies = lab.gf.execute(cards, suppliers, plan, limit=6)
        return current.order(labels, cards, replies), labels, feedback

    def buy(self):
        raw, labels, feedback = self.prepare(self.db.read())
        sent = self.db.publish(raw)[1][-1]
        reports = [[k, key, token, [feedback[i] for i in cells(labels, k)]]
                   for k, key, token, _ in sent]
        return reports

    def test_only_one_of_two_writers_can_book(self):
        initial = self.db.read()
        receipt = self.prepare(initial)[0]
        ready = Barrier(2)

        def compete():
            ready.wait(timeout=10)
            try:
                return self.db.publish(receipt)[1][4]
            except ValueError:
                return 0
        with ThreadPoolExecutor(max_workers=2) as pool:
            charges = list(pool.map(lambda _: compete(), range(2)))
        live = self.db.read()
        self.assertEqual((live.turn, live.spent, sum(x > 0 for x in charges)), (1, sum(charges), 1))
        with self.assertRaises(ValueError):
            self.db.publish(live.command('order', json.loads(receipt)[2]))
        self.assertEqual(live.snapshot(), self.db.read().snapshot())

    def test_returning_owner_does_not_restore_old_permission(self):
        old = self.buy()
        self.buy()
        first = self.db.read()
        for kind, step in (('revoke', 11), ('transfer', 12)):
            state = self.db.read()
            event = Entry(kind, 0, state.gi.token(0), step, 'first', 'test'+str(step))
            self.db.publish(state.command('authority', astuple(event)))
        live = self.db.read()
        self.assertNotEqual(first.gi.token(0), live.gi.token(0))
        self.assertEqual(first.gi.token(1), live.gi.token(1))
        with self.assertRaises(ValueError):
            self.db.publish(live.command('settle', [0, old]))
        old[0][-1] = None
        self.db.publish(live.command('settle', [0, old]))
        updated = self.db.read()
        self.assertEqual((updated.learned, updated.dropped, updated.spent), (6, 6, first.spent))
        self.assertFalse(updated.groups.agents[0].all)
        self.assertEqual(updated.groups.agents[1].all['all'], 6)

    def test_invalid_last_report_cannot_mutate_an_earlier_group(self):
        reports = self.buy()
        self.buy()
        state = self.db.read()
        before = state.snapshot()
        reports[1][3][-1] = [False, True]
        with self.assertRaises(ValueError):
            state.apply(state.command('settle', [0, reports]))
        self.assertEqual(state.snapshot(), before)
        reports[1][3][-1] = None
        with self.assertRaises(ValueError):
            self.db.publish(state.command('settle', [0, reports]))
        self.assertEqual(self.db.read().snapshot(), before)

    def test_legacy_write_or_modified_balance_disables_publication(self):
        original = self.db.read()
        with closing(self.db.host.connect()) as db, db:
            db.execute('UPDATE receipt SET spent=1')
        with self.assertRaises(ValueError):
            self.db.read()
        with closing(self.db.host.connect()) as db, db:
            db.execute('UPDATE receipt SET spent=0')
        entry = Entry('transfer', 0, original.gi.token(0), 11, 'second', 'legacy')
        self.db.host.append(original.gi.tip, entry)
        with self.assertRaises(ValueError):
            self.db.publish(self.prepare(original)[0])

    def test_wrong_reserved_slot_or_foreign_token_is_rejected(self):
        state = self.db.read()
        order, _, _ = self.prepare(state)
        for field in ('slot', 'scope', 'fee'):
            with self.subTest(field=field):
                altered = json.loads(order)
                if field == 'slot':
                    altered[2][5] = None
                elif field == 'scope':
                    altered[2][1][0][1] = altered[2][1][1][1]
                else:
                    altered[2][4] = [0]*12
                with self.assertRaises(ValueError):
                    self.db.publish(encode(altered))
        self.assertEqual(state.snapshot(), self.db.read().snapshot())

    def test_restart_with_delayed_claims_and_cold_control(self):
        row = lab.exercise(1288, self.directory)
        self.assertEqual(len(row['denied']), 8)
        self.assertGreater(sum(row['changed']), 0)
        self.assertEqual(row['log'][-1][-1][2:6], [14, 52, 120, 24])
        count, digest, snapshot = row['interruption']
        self.assertEqual(snapshot, row['log'][count-1][-1])
        self.assertEqual(digest, row['log'][count][-1][0])
