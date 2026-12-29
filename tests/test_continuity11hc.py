"""Properties of the exploration, evidence and debit paths plus real SQL failures."""
from contextlib import closing
from dataclasses import astuple
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from scripts import continuity11hc as lab, school11ho as ho
from vibeweights.advice11gf import Card, Model
from vibeweights.continuity11hc import Account, School, Trust, prospect
from vibeweights.journal11gi import Entry
from vibeweights.lessons11ho import validate


class Choice(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prior = Model.fit(lab.gf.calibration())

    def test_optional_rare_probe_only_when_it_beats_displaced_use(self):
        cheap = Card((-1, 0), False, True, 1, 0, False)
        better = Card((0, -1), False, True, 1, 0, False)
        low = Card((1, 1), False, True, 1, 0, False)
        tags = (0, 0, 1, 2)
        account = Account(turn=2, left=1)
        school = School(self.prior, 'hc')
        cards = (low, low, low, cheap)
        self.assertEqual(school.choose(tags, cards, account)[:2], ((0, 0, 0, 1), (3,)))
        self.assertEqual(School(self.prior, 'skip').choose(tags, cards, account)[0], (0,)*4)
        contested = (low, low, better, cheap)
        self.assertEqual(school.choose(tags, contested, account)[:2], ((0, 0, 1, 0), (2,)))
        self.assertEqual(school.choose(tags, (low,)*4, account)[0], (0,)*4)
        self.assertFalse(school.booked)

    def test_delayed_absence_does_not_reverse_the_vote(self):
        card = Card((0, 0), True, False, 1, 0, False)
        for mode, learned in [('hg', (1, 0)), ('penalty', (-1, 1, 0))]:
            x = Trust('teacher', self.prior, mode)
            ticket, _ = x.issue(((card, 1, 1), (card, 1, -1), (card, 1, 0)))
            delayed = ((None, 2), (False, 3), (None, 7))
            with self.assertRaises(ValueError):
                x.settle(ticket.key, delayed)
            x.issue(())
            self.assertEqual(x.assessed, ())
            self.assertEqual(prospect(x), 875)
            x.settle(ticket.key, delayed)
            self.assertEqual(prospect(x), 8000//11)
            self.assertEqual(x.assessed, learned)
            self.assertEqual(x.all['usage', False], 12)
            self.assertEqual(x.all['visible'], 1)
            with self.assertRaises(ValueError):
                x.settle(ticket.key, delayed)

    def test_active_conflict_updates_only_paid_signs_and_preserves_a_missing_reply(self):
        c = Card((1, 0), False, True, 1, 1, False)
        x = Trust('teacher', self.prior, 'hg')
        ticket, _ = x.issue(((c, 1, -1),)*10+((c, 2, 1), (c, 0, 0)))
        x.issue(())
        x.settle(ticket.key, ((True, 1),)*12)
        self.assertEqual(x.assessed, (-1,)*8)
        m = x.view()[0]
        self.assertEqual(m.release(c, 1, 0), m.release(c, 0, 0))
        self.assertEqual(m.counts['reply', False, 1, True, -1], 8)
        self.assertEqual(m.counts['reply', False, 1, False, 1], 8)

    def test_saving_can_displace_a_current_purchase_and_expires_at_deadline(self):
        tags = (0,)*8+(1,)*3+(2,)
        cards = (Card((-1, 0), False, True, 1, 1, False),)*12
        school = School(self.prior, 'hk')
        account = Account().advance('hk', 5, 10**9)
        self.assertEqual(school.choose(tags, cards, account)[0], (0,)*12)
        last = account.advance('hk', 0, 0)
        self.assertEqual(last.reserve('hk'), 0)
        self.assertEqual(sum(bool(x) for x in school.choose(tags, cards, last)[0]), 7)
        self.assertEqual(last.advance('hk', 7, 0).left, 12)

    def test_every_mix_of_budget_rules_respects_the_three_period_total(self):
        for rules in product(('hg', 'hk', 'share'), repeat=3):
            account = Account()
            spent = 0
            for arm in rules:
                limit = account.limit(arm)
                with self.assertRaises(ValueError):
                    account.advance(arm, limit+1, 1)
                account = account.advance(arm, limit, 1)
                spent += limit
            self.assertLessEqual(spent, 12)
            self.assertEqual(account.left, 12)

    def test_episode_retains_correct_uses_across_all_competing_arms(self):
        result = lab.episode(1190, True, self.prior)
        groups, accounts = result[4:6]
        self.assertGreater(accounts['hk'][1], 0)
        self.assertGreater(accounts['hk'][2], 0)
        for g in groups:
            demand = sum(g['free'][:3])
            for a, row in g.items():
                self.assertEqual(sum(row[:3]), demand)
                self.assertEqual(row[0]-row[-2]+row[-1], g[lab.ANCHORS.get(a, 'prior')][0])
                self.assertGreaterEqual(row[3], row[4]+row[5])
                self.assertGreaterEqual(row[4], row[10])


class Reissue(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name)

    def test_actual_crashes_with_retirement_and_return(self):
        result = ho.exercise(1316, ho.local(), self.work, True)
        before, after = result['interruption'][-2:]
        self.assertEqual(before[2:4], [2, 2])
        self.assertEqual(after[2:4], [3, 3])
        self.assertEqual(result['log'][-1][-1][2:7], [8, 9, 6, 2, [16, 28]])
        self.assertEqual(len(result['denied']), 10)

    def test_revoke_unrelated_case_preserves_live_reservation(self):
        db = ho.prepare(self.work, 1316, ho.local())
        state = db.create()
        db.publish(state.reserve())
        state = db.read()
        held = state.held
        old = state.pay()
        e = Entry('revoke', 1, state.gi.token(1), 22, 'first', 'test')
        db.publish(state.command('authority', astuple(e)))
        with self.assertRaises(ValueError):
            db.publish(old)
        state = db.read()
        self.assertEqual(state.held, held)
        db.publish(state.pay())
        self.assertEqual(db.read().spent, 2)

    def test_changed_curriculum_or_payment_cannot_reopen_same_database(self):
        db = ho.prepare(self.work, 1316, ho.local())
        first = db.create()
        db.publish(first.reserve())
        db.publish(db.read().pay())
        other = list(ho.local())
        other[0] = (*other[0][:5], 'same-price-other-choice')
        with self.assertRaises(ValueError):
            ho.SchoolLedger(db.host, tuple(other)).read()
        with closing(db.host.connect()) as conn, conn:
            conn.execute('UPDATE receipt SET spent=0')
        with self.assertRaises(ValueError):
            db.read()

    def test_ticket_identity_and_numeric_types_are_strict(self):
        row = ho.local()[0]
        for j, v in enumerate(('', 1, True, False, True, '')):
            with self.assertRaises(ValueError):
                validate(((*row[:j], v, *row[j+1:]),))
        with self.assertRaises(ValueError):
            validate((row, row))


class RealBridge(TestCase):
    def test_development_classrooms_and_crossed_receipts(self):
        from scripts import classroom11hb as hb
        report = json.loads(hb.encode(hb.run((0,), (0,), (0,), development=True)))
        tickets = tuple(hb.receipts(report))
        with self.assertRaises(ValueError):
            ho.bind(report, tickets)
        attached = ho.bind(report, tickets, development=True)
        self.assertEqual(len(attached), 48)
        self.assertEqual([r[:4] for r in attached], list(tickets))
        with self.assertRaises(ValueError):
            ho.bind(report, tickets[::-1], development=True)
        with self.assertRaises(ValueError):
            ho.bind(report, tickets[:-1], development=True)
        # Preserve a well-formed budget and change the evaluated outcome alone.
        service = report['rows'][0][4][0][-1][0]
        service[5] = (service[5]+1)%41
        with self.assertRaises(ValueError):
            ho.bind(report, hb.receipts(report), development=True)
