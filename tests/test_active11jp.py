import json
from dataclasses import replace
from pathlib import Path
import runpy
from unittest import TestCase

import numpy as np

from scripts import active11jp as runner
from vibeweights import active11jp as jp

VERIFY = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/transfer11ji/verify_jp.py'


class Questions(TestCase):
    def setUp(self):
        self.x = np.eye(2, 4, dtype=np.int64)*1024
        self.pool = np.array([[1000, 0, 100, 0], [0, 900, 0, 488], [700, 700, 0, 228],
                              [0, 0, 1024, 0], [0, 0, 960, 356], [0, 0, 0, 1024]], dtype=np.int64)

    def learner(self, mode='weighted'):
        return jp.Learner(mode, self.x, (4, 2), self.pool)

    def test_ties_and_first_decisions(self):
        expected = [4, 0, 2, 3, 4, 3, 2]
        for mode, position in zip(jp.ARMS, expected, strict=True):
            ticket = self.learner(mode).ask()
            self.assertEqual(ticket.position, position)
            self.assertEqual(ticket.prediction, 4 if position == 0 else 2)

    def test_weighting_can_reverse_coverage(self):
        # A dense pair points partly to the familiar class, an isolated point has zero margin.
        pool = np.array([[512, 0, 887, 0], [512, 0, 887, 0], [0, 0, 0, 1024]], dtype=np.int64)
        choices = [jp.Learner(m, self.x, (4, 2), pool).ask().position for m in ('weighted', 'coverage')]
        self.assertEqual(choices, [2, 0])

    def test_receipt_identity_and_validation(self):
        a, b = self.learner(), self.learner()
        t = a.ask()
        before = a.snapshot()
        with self.assertRaises(ValueError):
            a.ask()
        for u in (b.ask(), replace(t), None):
            with self.assertRaises(ValueError):
                a.settle(u, 1)
        for label in (True, -1, 15, 2.0):
            with self.assertRaises(ValueError):
                a.settle(t, label)
        np.testing.assert_array_equal(a.snapshot(), before)
        a.settle(t, 9)
        self.assertFalse(before[9].any())
        self.assertEqual(jp.predict(a.snapshot(), self.pool)[t.position], 9)
        with self.assertRaises(ValueError):
            a.settle(t, 9)

    def test_exhaustion_and_no_reuse(self):
        for mode in jp.ARMS:
            c, rows = self.learner(mode), []
            for _ in self.pool:
                t = c.ask()
                rows.append(t.position)
                c.settle(t, 3)
            self.assertEqual(sorted(rows), list(range(len(self.pool))))
            with self.assertRaises(ValueError):
                c.ask()

    def test_snapshots_and_pool_are_independent(self):
        a = self.learner()
        b = self.learner()
        self.pool[:] = 0
        self.x[:] = 0
        a.snapshot()[:] = 0
        for c in (a, b):
            t = c.ask()
            c.settle(t, 7)
        np.testing.assert_array_equal(a.snapshot(), b.snapshot())
        self.assertTrue(a.snapshot()[7].any())

    def test_invalid_input(self):
        for bad in (self.x.astype(float), -self.x, self.x+1024, self.x*0, self.x[:, :2]):
            with self.assertRaises(ValueError):
                jp.Learner('margin', bad, (0, 1), self.pool)
        for labels in ((0,), (0, 0), (1, 15), (True, 1)):
            with self.assertRaises(ValueError):
                jp.Learner('weak', self.x, labels, self.pool)
        with self.assertRaises(ValueError):
            self.learner('not-a-policy')


class SmallSchool(TestCase):
    def setUp(self):
        rng = np.random.default_rng(550)
        self.train = tuple(rng.integers(1, 200, (93, 8), dtype=np.int64) for _ in range(15))
        self.test = tuple(rng.integers(1, 200, (16, 8), dtype=np.int64) for _ in range(15))

    def test_payment_and_separation(self):
        new, (x, y), (pool, answers) = runner.split('a', 78000, self.train)
        self.assertEqual(sorted(set(range(15))-set(y)), new)
        self.assertEqual(len(set(map(tuple, np.vstack((pool, x))))), 150)
        for k in range(15):
            self.assertEqual(answers.count(k), 8)
            self.assertEqual(y.count(k), 0 if k in new else 3)
        with self.assertRaises(ValueError):
            runner.split('a', 78008, self.train)

    def test_unpaid_labels_cannot_change_training(self):
        _, initial, pool = runner.split('a', 78000, self.train)
        x, y = pool
        trace, heads = runner.teach('weighted', initial, pool)
        altered = tuple(v if i in trace[::3] else (v+1) % 15 for i, v in enumerate(y))
        second, again = runner.teach('weighted', initial, (x, altered))
        self.assertEqual(second, trace)
        np.testing.assert_array_equal(heads, again)

    def test_hidden_exam_and_unassigned_positions(self):
        base = runner.school('a', 78000, self.train, self.test)
        for x in self.test:
            x[:8] = 0
        self.assertEqual(runner.school('a', 78000, self.train, self.test), base)
        changed = runner.school('a', 78000, self.train, self.test[::-1])
        self.assertNotEqual(base, changed)
        for a in jp.ARMS:
            self.assertEqual(base['arms'][a]['trace'], changed['arms'][a]['trace'])

    def test_independent_rebuild_and_mutations(self):
        v = runpy.run_path(str(VERIFY))
        actual = runner.school('a', 78001, self.train, self.test)
        expected = v['solve']('a', 78001, self.train, self.test)
        self.assertEqual(actual, expected)
        self.assertEqual(runner.summarize([actual]), v['report']([expected]))
        arm = actual['arms']['weighted']
        stage = arm['stages'][3]

        def check():
            v['check']((json.dumps(actual, sort_keys=True, separators=(',', ':'))+'\n').encode(), expected)

        check()
        for target, key in [(arm, 'trace'), (arm, 'discovery'), (actual, 'new'),
                            (stage, 'head'), (stage, 'new'), (stage, 'paid'), (stage, 'prediction')]:
            saved = target[key]
            target[key] = False
            with self.assertRaises(ValueError):
                check()
            target[key] = saved
        check()
