from dataclasses import replace
import json
from pathlib import Path
import runpy
from unittest import TestCase

import numpy as np

from scripts import batch11jt as runner
from vibeweights import batch11jt as jt

VERIFY = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/transfer11ji/verify_jt.py'


class DelayedLabels(TestCase):
    def setUp(self):
        self.x = np.eye(2, 4, dtype=np.int64)*1024
        self.pool = np.repeat(np.array([[0, 0, 0, 1024]], dtype=np.int64), 10, axis=0)

    def learner(self, arm='mix30'):
        return jt.Learner(arm, self.x, (17, 2), self.pool)

    def test_no_in_batch_learning(self):
        for arm in jt.ARMS:
            c = self.learner(arm)
            old = c.snapshot()
            t = c.ask()
            self.assertEqual(t.positions, tuple(range(5)))
            self.assertEqual(t.predictions, (2,)*5)
            np.testing.assert_array_equal(old, c.snapshot())
            c.settle(t, (76,)*5)
            self.assertFalse(old[76].any())
            nxt = c.ask()
            self.assertEqual(nxt.predictions, (76,)*5)
            self.assertEqual(nxt.positions, tuple(range(5, 10)))
            c.settle(nxt, (76,)*5)
            with self.assertRaises(ValueError):
                c.ask()

    def test_reject_partial_out_of_order_or_repeated_settlement(self):
        c = self.learner()
        t = c.ask()
        before = c.snapshot()
        with self.assertRaises(ValueError):
            c.ask()
        for foreign in (self.learner().ask(), replace(t), None):
            with self.assertRaises(ValueError):
                c.settle(foreign, (1,)*5)
        for incomplete in ((1,)*4, (1,)*6, (1, 2, 3, 4, -1), (1, 2, 3, 4, 77), (1, 2, 3, 4, True)):
            with self.assertRaises(ValueError):
                c.settle(t, incomplete)
            np.testing.assert_array_equal(before, c.snapshot())
        c.settle(t, (1,)*5)
        with self.assertRaises(ValueError):
            c.settle(t, (1,)*5)

    def test_fixed_change_and_adaptive_return(self):
        for n in (15, 30, 60):
            self.assertEqual(jt.rule(f'mix{n}', (False,)*(n-5)), 'weighted')
            self.assertEqual(jt.rule(f'mix{n}', (True,)*n), 'margin')
        flags = (True, False, False, False, False)
        history = flags+(False,)*5
        self.assertEqual(jt.rule('adaptive', flags), 'weighted')
        self.assertEqual(jt.rule('adaptive', history), 'margin')
        self.assertEqual(jt.rule('adaptive', history+flags), 'margin')
        self.assertEqual(jt.rule('adaptive', history+flags+flags), 'weighted')
        with self.assertRaises(ValueError):
            jt.rule('adaptive', (False,)*11)

    def test_repeated_new_label_counts_once(self):
        c = jt.Learner('adaptive', self.x, (17, 2), np.tile(self.pool, (2, 1)))
        for _ in range(2):
            t = c.ask()
            self.assertEqual(t.mode, 'weighted')
            c.settle(t, (32,)*5)
        t = c.ask()
        self.assertEqual(t.mode, 'margin')
        c.settle(t, (33, 34, 33, 34, 32))
        self.assertEqual(c.ask().mode, 'weighted')

    def test_planned_vectors_cover_duplicates_before_feedback(self):
        pool = np.vstack((self.pool, np.array([[0, 0, 1024, 0]], dtype=np.int64)))
        for mode in ('coverage', 'weighted', 'novel'):
            c = jt.Learner(mode, self.x, (0, 1), pool)
            self.assertEqual(c.ask().positions[:2], (0, 10))

    def test_invalid_inputs(self):
        for mode in ('mix20', None, 'future'):
            with self.assertRaises(ValueError):
                self.learner(mode)
        for labels in ((0,), (0, 0), (1, 77), (False, 3)):
            with self.assertRaises(ValueError):
                jt.Learner('adaptive', self.x, labels, self.pool)


class School(TestCase):
    def setUp(self):
        rng = np.random.default_rng(550)
        self.train = tuple(rng.integers(1, 200, (35, 7), dtype=np.int64) for _ in range(77))
        self.test = tuple(rng.integers(1, 200, (32, 7), dtype=np.int64) for _ in range(77))

    def test_draw_and_unpurchased_answers(self):
        new, first, pool = runner.split(78100, self.train)
        self.assertEqual(sorted(set(range(77))-set(first[1])), new)
        self.assertEqual(len(set(map(tuple, np.vstack((first[0], pool[0]))))), 464)
        trace, heads = runner.teach('adaptive', first, pool)
        bought = [j for _, pos, _, _ in trace for j in pos]
        self.assertEqual(len(set(bought)), 90)
        y = tuple(v if i in bought else (v+1) % 77 for i, v in enumerate(pool[1]))
        altered, again = runner.teach('adaptive', first, (pool[0], y))
        self.assertEqual(altered, trace)
        np.testing.assert_array_equal(heads, again)
        with self.assertRaises(ValueError):
            runner.split(78108, self.train)

    def test_independent_rebuild_excluded_exam_and_mutations(self):
        v = runpy.run_path(str(VERIFY))
        expected = v['solve'](78101, self.train, self.test)
        for x in self.test:
            x[:16] = 0
        actual = runner.school(78101, self.train, self.test)
        self.assertEqual(actual, expected)
        self.assertEqual(runner.summarize([actual]), v['report']([expected]))
        arm = actual['arms']['adaptive']
        stage = arm['stages'][-1]

        def check():
            v['check']((json.dumps(actual, sort_keys=True, separators=(',', ':'))+'\n').encode(), expected)

        check()
        for target, key in [(arm, 'trace'), (arm, 'switches'), (arm, 'weighted'),
                            (stage, 'head'), (stage, 'new'), (stage, 'paid'), (stage, 'prediction')]:
            saved = target[key]
            target[key] = False
            with self.assertRaises(ValueError):
                check()
            target[key] = saved
        check()
