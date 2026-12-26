"""Checks on real BB predictions plus adversarial attribution and reward tests."""
import dataclasses
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import study11bd as bd
from vibeweights.repair11bd import predict


class RepairTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = bd.load(bd.BA, bd.BB)
        cls.rows = bd.cases(11901, 0, False)
        cls.sample = bd.collect(cls.base, cls.rows)

    def test_split(self):
        for seed in bd.SEEDS:
            rows = [r for t in (True, False) for b in (0, 1) for r in bd.cases(seed, b, t)]
            self.assertEqual(len(set(r.request()[0] for r in rows)), 192)
            self.assertEqual(len(set(r.args for r in rows)), 192)

    def test_contrast(self):
        q = np.array([.8, .19, .01])
        np.testing.assert_array_equal(q, bd.amplify(q, bd.contrast(q, q)))
        delta = bd.contrast(np.array([.01, .98, .01]), q)
        np.testing.assert_array_equal(delta, [1., -1., 0.])
        z = bd.amplify(q, np.ones(3))
        self.assertAlmostEqual(z[0] / z[1], 80 / 19)
        self.assertAlmostEqual(z[0] / z[2], 80 * np.e)

    def test_false_reward_missing_cause_swapped_action(self):
        f = self.sample[0][0]
        row = self.rows[0]
        ref = bd.references([row])[0]
        values = [(i, bd.outcome(*self.base, i, row.args)) for i in f.choices]
        rewards = self.sample[1][0]
        bd.verify(row, ref, f, values, rewards)
        with self.assertRaisesRegex(ValueError, "false reward"):
            bd.verify(row, ref, f, values, (not rewards[0], *rewards[1:]))
        with self.assertRaisesRegex(ValueError, "missing cause"):
            bd.verify(dataclasses.replace(row, slot=-1), ref, f, values, rewards)
        with self.assertRaisesRegex(ValueError, "misattributed"):
            bd.verify(row, ref, f, [(7, ref), *values[1:]], rewards)

    def test_common_mistake_coincident_value(self):
        row = bd.Case("Messreihe", "Singulettkorrelation", (0., 0.), 38)
        f = bd.forecast(self.base, row)
        self.assertEqual(f.choices, (42, 42, 42))
        values = [(42, .5)] * 3
        with self.assertRaisesRegex(ValueError, "false reward"):
            bd.verify(row, .5, f, values, (True,) * 3)
        self.assertEqual(bd.diagnose([bd.collect(self.base, [row])])["common_error"], 1)

    def test_equal_budget_and_signs(self):
        fs, rs = self.sample
        arms, _ = bd.curricula(fs, rs, np.random.default_rng(42))
        all_steps = {name: list(options) for name, options in arms.items()}
        self.assertEqual(set(map(len, all_steps.values())), {96})
        self.assertEqual(set(all_steps), set(bd.BD1 + bd.BD2))
        expected = [sign for pair in rs for sign in pair[:2]]
        for k in bd.BD1[:3]:
            self.assertEqual([g > 0 for _, _, g in all_steps[k]], expected)
            self.assertAlmostEqual(sum(abs(g) for _, _, g in all_steps[k]), 96)
        self.assertTrue(all(g == 1 for _, _, g in all_steps["success"]))

    def test_corrupt_readout(self):
        for w in (np.zeros((50, 49)), np.full((50, 50), np.nan)):
            with self.assertRaisesRegex(ValueError, "readout"):
                predict(*self.base, [self.rows[0].request()], w)

    def test_tiny_restart(self):
        rows = self.rows[:3]
        zero = np.zeros((50, 50))
        changed = zero.copy()
        changed[0] = 100 * np.array(self.sample[0][0].x)
        before, during, after = bd.isolated(rows, [zero, changed, zero])
        self.assertEqual(before, after)
        self.assertEqual(during[0], [0, None])
        self.assertNotEqual(before[0], during[0])

    def test_equal_assessments_train_identically(self):
        rows = [bd.Case("123", text, (.5, .25), 38 + i)
                for i, text in enumerate(("X Plus", "Y Plus", "Z Null"))]
        fs, rs = bd.collect(self.base, rows)
        arms, _ = bd.curricula(fs, rs, np.random.default_rng(42))
        # Nonzero initial state ensures a real update even for self-distillation.
        start = np.eye(50) * .2
        w = {k: start.copy() for k in bd.BD2}
        for k in w:
            bd.fit(w[k], arms[k])
            np.testing.assert_array_equal(w[k], w["contrast"])
        self.assertFalse(np.array_equal(start, w["contrast"]))

    def test_no_reward_leak_into_contrast(self):
        fs, rs = self.sample
        flipped = [tuple(not sign for sign in pair) for pair in rs]
        a, b = [bd.curricula(fs, data, np.random.default_rng(12))[0] for data in (rs, flipped)]
        for k in bd.BD2:
            for (_, x, _), (_, y, _) in zip(a[k], b[k], strict=True):
                np.testing.assert_array_equal(x, y)

    def test_gate_requires_margin_retention_and_rank(self):
        control = dict(ok=20, lost=2)
        scores = {k: control.copy() for k in bd.BD2}
        data = dict(bb=18, pre=dict(auc=.61, repair=5, damage=5), scores=scores)
        scores["contrast"]["ok"] = 21
        self.assertFalse(bd.clears(data, bd.BD2))
        scores["contrast"]["ok"] = 22
        self.assertTrue(bd.clears(data, bd.BD2))
        scores["contrast"]["lost"] = 3
        self.assertFalse(bd.clears(data, bd.BD2))
        scores["contrast"]["lost"] = 2
        data["pre"]["auc"] = .6
        self.assertFalse(bd.clears(data, bd.BD2))
