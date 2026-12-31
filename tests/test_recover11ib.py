"""Exercise the local classroom, including invalid price evidence and real process death."""
from dataclasses import replace
from fractions import Fraction
from itertools import permutations
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scripts import recover11ib as ib
from vibeweights.recover11ib import Price


class RecoverTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.course = ib.Course(15)
        cls.intro, cls.rows, cls.final, cls.fork = cls.course.reference()

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/'group.db'
        self.contract = self.course.contract()
        ib.journal.create(self.path, self.contract, self.intro)

    def seed(self, rows):
        for t, body in enumerate(rows):
            ib.journal.advance(self.path, self.contract, t, lambda first, history: body)

    def test_paid_contrast_changes_a_real_purchase(self):
        a, b, c = map(json.loads, self.rows[:3])
        self.assertEqual(a['after']['model'], [])
        self.assertEqual(a['after']['visible'], [50, 49])
        self.assertEqual(b['after']['visible'], [119, 123])
        x = b['after']['design']
        exact = [round(Fraction(400000000*v, 320000+sum(z*z for z in x))) for v in x]
        self.assertEqual(b['after']['model'], exact)
        self.assertEqual(c['main']['flex'], [1, 0, 0, 1])
        self.assertEqual([r['slot'] for r in c['main']['receipts']], [-1, 0, 0, 1])
        self.assertEqual(c['main']['left'], 1)
        self.assertEqual(self.course.restore(self.intro, self.rows), self.final)

    def test_impossible_price_states_and_foreign_reports(self):
        p = self.fork.price
        for change in (dict(t=True), dict(t=-1), dict(t=7), dict(t=0), dict(design=[]),
                       dict(visible=(321, 0)), dict(visible=(True, 1)), dict(visible=(0, -1)),
                       dict(t=1, visible=(161, 0)), dict(visible=(1,)), dict(t=3, retired=True),
                       dict(retired=1), dict(design=(0,)*12), dict(model=(0,)*12)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                replace(p, **change)
        retired = p.withdraw()
        self.assertEqual(retired.model, ())
        with self.assertRaises(ValueError):
            replace(retired, model=p.model)
        with self.assertRaises(ValueError):
            retired.withdraw()
        with self.assertRaises(ValueError):
            Price().observe((), 4, (object(),)*4)

    def test_restore_cannot_teach_old_periods(self):
        self.seed(self.rows[:2])
        room = ib.hb.Room
        with patch.object(ib.hb, 'start', side_effect=AssertionError), patch.object(ib.hb, 'Room', wraps=room) as rooms:
            actual = self.course.advance(self.path, 2, order=(2, 0, 3, 1))
        self.assertEqual(actual, self.rows[2])
        self.assertEqual([(call.args[1], call.args[2]) for call in rooms.call_args_list],
                         [(3054, 2), (3052, 2), (3055, 2), (3053, 2)])

    def test_orders_and_invalid_deliveries(self):
        self.assertEqual(sorted(o for i in range(4) for o in ib.deliveries(i)), list(permutations(range(4))))
        with patch.object(ib.hb, 'Room', side_effect=AssertionError):
            for order in ((0, 1), (0, 1, 1, 2), (False, 1, 2, 3), (0, 1, 2, 4)):
                with self.assertRaises(ValueError):
                    self.course.advance(self.path, 0, order=order)
            with self.assertRaises(ValueError):
                self.course.advance(self.path, 0, withdraw=True)
            with self.assertRaises(ib.journal.StalePeriod):
                self.course.advance(self.path, 1)
        self.assertFalse(ib.journal.read(self.path, self.contract)[1])

    def test_semantic_damage_even_under_a_valid_journal_digest(self):
        for field in ('design', 'visible', 'model', 'retired', 'delivery', 'price', 'transfer', 'missing', 'counts'):
            row = json.loads(self.rows[1])
            if field in ('design', 'visible', 'model'):
                row['after'][field][0] += 1
            elif field == 'retired':
                row['after'][field] = True
            elif field == 'delivery':
                row['probe']['receipts'].reverse()
            elif field == 'price':
                row['probe']['left'] += 1
            elif field == 'transfer':
                row['main'] = row['probe']
            elif field == 'missing':
                del row['probe']
            else:
                row['probe']['receipts'][0]['counts'][0] = 6
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.course.restore(self.intro, (self.rows[0], ib.encode(row)))
        row['after']['visible'][0] += 1
        self.seed((self.rows[0], ib.encode(row)))
        with patch.object(ib.hb, 'Room', side_effect=AssertionError), self.assertRaises(ValueError):
            self.course.advance(self.path, 2)
        self.assertEqual(len(ib.journal.read(self.path, self.contract)[1]), 2)

    def test_contract_mismatch_refused_before_any_lesson(self):
        with patch.object(ib.hb, 'Room', side_effect=AssertionError):
            for change in (dict(probe=[]), dict(arm='flex'), dict(withdrawal=3), dict(policy='other')):
                changed = ib.encode(dict(json.loads(self.contract), **change))
                with self.assertRaisesRegex(ValueError, 'different FT course'):
                    ib.journal.advance(self.path, changed, 0, None)

    def test_withdrawal_survives_reload_and_cannot_rewrite_history(self):
        self.seed(self.rows[:4])
        with self.assertRaises(ValueError):
            self.course.advance(self.path, 4, withdraw=1)
        body = self.course.advance(self.path, 4, withdraw=True)
        initial, rows, _ = ib.journal.read(self.path, self.contract)
        self.assertEqual(rows, self.rows[:4]+(body,))
        self.assertTrue(self.course.restore(initial, rows).price.retired)
        with self.assertRaises(ib.journal.StalePeriod):
            self.course.advance(self.path, 4)
        with self.assertRaises(ValueError):
            self.course.advance(self.path, 5, withdraw=True)
        self.assertEqual(json.loads(self.course.advance(self.path, 5))['after']['model'], [])

    def test_process_exits_competing_restarts_and_counterfactual(self):
        group = ib.experiment(self.path.with_name('run.db'), 15)
        self.assertEqual(group['exits'], [71, 72, 0])
        self.assertEqual(group['race'], dict(entered=[5], winners=[0, 1], stale=4))
        self.assertEqual(ib.summarize([group])['changed'], 1)
        self.assertEqual(group['withdrawn']['rows'][0]['after']['model'], [])
        self.assertNotEqual(group['tip'], group['withdrawn']['tip'])
