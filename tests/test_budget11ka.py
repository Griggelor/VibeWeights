from hashlib import sha256
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from scripts import price11ka as runner
from vibeweights import budget11ka as ka

DIR = Path(__file__).resolve().parents[1] / 'docs/evidence/pt11/utility11jy'


class Budget(TestCase):
    def setUp(self):
        self.base = 1024 * np.eye(7, dtype=np.int64)
        self.rows = np.zeros_like(self.base)
        self.y = np.arange(7, dtype=np.int64)
        self.visits = 0

    def inspect(self):
        self.visits += 1
        return self.base[0]

    def pick(self, arm='value', step=3, lag=0, price=1, blocks=1):
        return ka.decide(arm, price, step, lag, self.base, self.rows,
                         np.tile(self.base, (blocks, 1)), np.tile(self.y, blocks), self.inspect)

    def test_sunk_cost_even_if_refused(self):
        d = self.pick()
        self.assertEqual((self.visits, d.action, d.pairs, d.probes), (1, 'none', 42, 7))
        self.assertEqual(ka.tariff(d, 1), 1)
        self.assertEqual(ka.tariff(d, 4), 4)

    def test_unopened_and_blind(self):
        for arm in ('none', 'lesson', 'row'):
            d = self.pick(arm)
            self.assertEqual((d.action, d.checked), (arm, False))
            self.assertEqual(ka.tariff(d, 1), 0 if arm == 'none' else 4)
        self.assertEqual(self.pick(blocks=0, step=3, lag=3).action, 'lesson')
        self.assertEqual(self.pick(blocks=0, step=4, lag=3).action, 'none')
        self.assertEqual(self.visits, 0)

    def test_doubling_counts_answers(self):
        for i in range(7):
            d = self.pick('double', 6, blocks=i)
            self.assertEqual(d.checked, i in (1, 2, 4))
        self.assertEqual(self.visits, 3)

    def test_reject_invalid_state_before_access(self):
        for kw in [dict(arm='x'), dict(price=True), dict(step=7), dict(lag=-1),
                   dict(blocks=3, step=2)]:
            with self.assertRaises(ValueError):
                self.pick(**kw)
        self.rows[4] = self.base[4]
        with self.assertRaises(ValueError):
            self.pick()
        self.assertEqual(self.visits, 0)

    def test_nearest_direction_and_ties(self):
        self.assertEqual(self.pick('nearest', 0, blocks=0).action, 'row')
        self.assertEqual(self.pick('nearest', 2).action, 'lesson')
        self.assertEqual(ka.choose_lesson(self.base, self.base[::-1].copy()), 0)
        pool = self.base.copy()
        pool[4, 3] = 1024
        self.assertEqual(ka.choose_lesson(self.base, pool), 4)

    def test_independent_full_reteach_for_all_ordered_pairs(self):
        rng = np.random.default_rng(412)
        sums = rng.integers(1, 6, size=(7, 9))
        x = rng.integers(0, 3, size=(21, 9)) + 1
        y = np.arange(21, dtype=np.int64) % 7
        accepted = np.zeros_like(sums)
        accepted[:2] = 1024 * np.eye(2, 9, dtype=np.int64)

        def classify(rows):
            def unit(row):
                return np.rint(row * (1024 / np.sqrt(row @ row)))
            model = np.stack([unit(unit(r)+v) if v.any() else unit(r)
                              for r, v in zip(rows, accepted, strict=True)])
            return (x @ model.T).argmax(axis=1) == y

        before = classify(sums)
        expected = 0
        for i, label in enumerate(y):
            changed = sums.copy()
            changed[label] += x[i]
            after = classify(changed)
            expected += int(np.delete(after, i).sum() - np.delete(before, i).sum())
        self.assertNotEqual(expected, 0)
        d = ka.decide('value', 1, 3, 0, sums, accepted, x, y, lambda: accepted[0])
        self.assertEqual(d.lesson_delta, expected)
        self.assertEqual(d.pairs, 420)

    def test_action_and_purchase_fee_on_positive_evidence(self):
        # The last class receives a signal not represented by its local row.
        sums = np.pad(self.base, ((0, 0), (0, 1)))
        x = sums.copy()
        x[6] = 0
        x[6, 7] = 1024
        d = ka.decide('value', 1, 6, 3, sums, np.zeros_like(sums), x, self.y, lambda: x[6])
        self.assertEqual((d.action, d.row_delta, d.checked), ('row', 1, True))
        self.assertEqual(ka.tariff(d, 1), 5)
        expensive = ka.decide('value', 4, 6, 3, sums, np.zeros_like(sums),
                              np.tile(x, (3, 1)), np.tile(self.y, 3), lambda: x[6])
        self.assertEqual(ka.tariff(expensive, 4), 20)
        block = np.tile(sums, (3, 1))
        block[6] = x[6]
        for price, expected in ((1, 'row'), (4, 'none')):
            d = ka.decide('value', price, 6, 3, sums, np.zeros_like(sums),
                          block, np.tile(self.y, 3), lambda: x[6])
            self.assertEqual(d.action, expected)

    def test_order_of_evidence_immaterial(self):
        x = np.roll(self.base, 1, axis=0)
        a = ka.decide('value', 1, 4, 0, self.base, self.rows, x, self.y, self.inspect)
        b = ka.decide('value', 1, 4, 0, self.base, self.rows, x[::-1], self.y[::-1], self.inspect)
        self.assertEqual(a, b)


class Schedule(TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(786)
        cls.train = [rng.integers(0, 12, size=(25, 12)) for _ in range(77)]
        cls.test = [rng.integers(0, 12, size=(16, 12)) for _ in range(77)]
        cls.groups, cls.signature = runner.prepare(79000, cls.train, cls.test)
        cls.audit = runpy.run_path(str(DIR/'verify_ka.py'))

    def test_separate_reconstruction_of_every_path(self):
        groups, signature = self.audit['prepare'](79000, self.train, self.test)
        self.assertEqual(signature, self.signature)
        for arm in ka.ARMS:
            for delay in (0, 3):
                for lag in (0, 3):
                    a, b = sha256(), sha256()
                    args = ('mixed', delay, lag, 4, arm)
                    r = runner.episode(self.groups[0], *args, a)
                    s = self.audit['solve'](groups[0], *args, b)
                    self.assertEqual((r, a.digest()), (s, b.digest()))

    def test_delayed_teaching_and_withdrawal(self):
        def run(arm, delay, lag):
            values = runner.episode(self.groups[2], 'right', delay, lag, 1, arm, sha256())
            return dict(zip(runner.FIELDS, values, strict=True))
        early = run('lesson', 0, 0)
        late = run('lesson', 0, 3)
        self.assertEqual(late['late'], 3)
        self.assertEqual(late['final'], early['final'])
        self.assertEqual(late, run('lesson', 3, 3))
        self.assertEqual(run('row', 3, 0)['withdrawn'], run('none', 0, 0)['final'])
        self.assertEqual(run('value', 0, 0)['checks'], 6)
        self.assertEqual(run('value', 3, 0)['checks'], 3)

    def test_unknown_labels_and_exam_cannot_steer(self):
        base, giver, lessons, control, exam, before = self.groups[0]
        other = (base, giver, [(row, (y+1) % 7) for row, y in lessons],
                 control, exam, before)
        a, b = sha256(), sha256()
        args = ('mixed', 0, 0, 1, 'row')
        self.assertEqual(runner.episode(other, *args, a), runner.episode(self.groups[0], *args, b))
        self.assertEqual(a.digest(), b.digest())
        def actions(panel):
            events = []
            def capture(*args):
                move = pick(*args)
                events.append(move)
                return move
            pick = ka.decide
            with patch.object(ka, 'decide', capture):
                runner.episode((base, giver, lessons, control, panel, before),
                               'mixed', 0, 0, 1, 'value', sha256())
            return events
        self.assertEqual(actions(exam), actions(exam[::-1]))

    def test_legacy_numpy_default_integer_width(self):
        arange = np.arange

        def narrow(*args, **kwargs):
            kwargs.setdefault('dtype', np.int32)
            return arange(*args, **kwargs)

        def trial():
            stamp = sha256()
            values = runner.episode(self.groups[0], 'mixed', 0, 0, 1, 'value', stamp)
            return values, stamp.digest()

        expected = trial()
        with patch.object(np, 'arange', narrow):
            self.assertEqual(trial(), expected)

    def test_unbilled_inspection_aborts(self):
        def fake(*args):
            args[-1]()
            return ka.Decision('none')
        with patch.object(ka, 'decide', fake), self.assertRaises(ArithmeticError):
            runner.episode(self.groups[0], 'mixed', 0, 0, 1, 'none', sha256())

    def test_truncated_or_altered_inputs(self):
        with self.assertRaises(ValueError):
            runner.prepare(79000, self.train[:-1], self.test)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in runner.js.FILES:
                (root/name).write_bytes(b'wrong')
            with self.assertRaises(ValueError):
                runner.run(root)
            with self.assertRaises(ValueError):
                list(self.audit['read'](root))

    def test_mutated_proof(self):
        verify = self.audit['verify']
        with TemporaryDirectory() as tmp, patch.dict(verify.__globals__, {
                'read': lambda _: (self.train, self.test)}):
            path = Path(tmp)/'altered.json'
            runs = {}
            case = dict(fit='mixed', delay=0, lag=0, price=1, runs=runs)
            for arm in ka.ARMS:
                h = sha256()
                rows = [runner.episode(g, 'mixed', 0, 0, 1, arm, h) for g in self.groups]
                runs[arm] = [np.sum(rows, axis=0).tolist(), h.hexdigest()]
            for field in ('hits', 'won', 'lost', 'checks', 'pairs', 'cost16', 'withdrawn', 'trace'):
                values, trace = runs['value']
                if field == 'trace':
                    runs['value'][1] = '0'*64
                else:
                    values[runner.FIELDS.index(field)] += 1
                path.write_bytes(runner.wire({'schools': [{'cases': [case]}]})+b'\n')
                with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'KA mismatch'):
                    verify(path, Path(tmp))
                if field != 'trace':
                    values[runner.FIELDS.index(field)] -= 1
                runs['value'][1] = trace
