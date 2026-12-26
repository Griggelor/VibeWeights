"""Independent low-rank reconstruction and exact replay counterexamples."""
import unittest

import numpy as np

from vibeweights.replay11bj import Setting, margins, schedule, update
from vibeweights.retention11bf import empty


class ReplayTest(unittest.TestCase):
    def test_exact_cost_and_no_unseen_cases(self):
        for strategy in ("none", "fixed", "error"):
            history = []
            for phase in range(3):
                order = schedule(phase, history, -np.arange(32*(phase+1)), strategy)
                replay = [i for i in order if i < 32*phase]
                self.assertTrue(set(replay) <= set(history))
                self.assertEqual(len(order), 32)
                if phase == 1 and strategy == "error":
                    self.assertEqual(replay, [31, 30])
                if phase == 2 and strategy == "error":
                    self.assertEqual(replay, [31, 62])  # 63 was skipped at phase one.
                if phase == 2 and strategy == "fixed":
                    self.assertEqual(replay, [0, 32])
                history += order
            self.assertEqual(len(history), 96)
            self.assertEqual(len(set(history)), 96 if strategy == "none" else 92)

    def test_margins_and_ties(self):
        x = np.zeros(50)
        x[7], x[8] = .25, .75
        gaps = margins(empty(), [(x, 7), (x, 8), (x, 9)])
        np.testing.assert_array_equal(gaps, [-3., 3., -4.5])
        order = schedule(1, list(reversed(range(32))), np.zeros(64), "error")
        self.assertEqual((order[15], order[31]), (0, 1))

    def test_dense_reference_every_update(self):
        rng = np.random.default_rng(998)
        w, factors = np.zeros((50, 50)), empty()
        for i in range(24):
            x = rng.normal(size=50)
            x /= np.linalg.norm(x)
            p = np.exp(6*x + w.dot(x))
            w += .125 * np.outer(np.eye(50)[i] - p/p.sum(), x)
            u, d, vt = np.linalg.svd(w, full_matrices=False)
            w = (u[:, :4] * d[:4]) @ vt[:4]
            factors = update(factors, x, i, Setting(rank=4, rate=.125))
            np.testing.assert_allclose(factors[0] @ factors[1], w, atol=1e-10, rtol=0)

    def test_precision_separated(self):
        x = np.random.default_rng(11).uniform(-1, 1, 50)
        results = []
        for setting in (Setting(), Setting(storage="float32"), Setting(arithmetic="float32")):
            factors = empty()
            for i in range(16):
                factors = update(factors, np.roll(x, i), i, setting)
            self.assertTrue(all(w.dtype == setting.storage for w in factors))
            results.append(factors[0].astype(float) @ factors[1].astype(float))
        for i in range(3):
            self.assertGreater(np.linalg.norm(results[i] - results[i-1]), 1e-10)
            np.testing.assert_allclose(results[i], results[i-1], atol=1e-4, rtol=0)

    def test_invalid_budget_state(self):
        for kwargs in (dict(rank=0), dict(rate=np.nan), dict(storage="int8")):
            with self.assertRaises(ValueError):
                Setting(**kwargs)
        for history in ([0], [1, 2, 32], [-1, 0, 1]):
            with self.assertRaises(ValueError):
                schedule(1, history, np.ones(64), "error")
        with self.assertRaises(ValueError):
            schedule(1, [1, 2], np.full(64, np.nan), "error")
