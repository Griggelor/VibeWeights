"""BG2 parity, crossed controls, held-out scoring and causal ablations."""
import json
import unittest
from unittest.mock import patch

import numpy as np

import study11bg as bg
from vibeweights.evolution11bg import (
    N_CANDIDATES, N_RULE, N_TOTAL, candidates, replay, select, teach,
)
from vibeweights.learning11be import ARMS, course


class EvolutionTest(unittest.TestCase):
    def test_population_masks_and_reset(self):
        # Distinguish a carried parameter from a restart at the original parent.
        root = np.ones(N_TOTAL)
        prior = np.tile(root, (4, 1))
        prior[0, N_RULE:] = 3
        prior[1, :N_RULE] = 4
        prior[2:] = 5
        p = candidates(prior, root, np.ones((N_CANDIDATES-1, N_TOTAL)))
        np.testing.assert_array_equal(p[0, :, :N_RULE], 1)
        np.testing.assert_array_equal(p[1, :, N_RULE:], 1)
        np.testing.assert_array_equal(p[2, 0], 5)
        np.testing.assert_array_equal(p[3, 0], 1)
        np.testing.assert_allclose(p[2, 1] - p[3, 1], 4)
        scores = np.zeros(p.shape[:2])
        scores[:, 3] = -1
        new, indices = select(p, scores)
        np.testing.assert_array_equal(indices, 3)
        np.testing.assert_array_equal(new, p[:, 3])
        scores[0, 0] = np.nan
        with self.assertRaises(ValueError):
            select(p, scores)

    def test_exact_bg1_reconstruction(self):
        rng = np.random.default_rng(9521)
        training, _ = bg.block(rng, "linear", 2)
        rule = rng.normal(size=N_RULE)
        w = rng.normal(size=bg.WIDTH)
        original = course(w, *training, 432, rule)
        copy, _, counts = teach(np.tile(w, (9, 1)), np.tile(np.r_[rule, 0, 0, 0], (9, 1)),
                                *training, np.r_[np.arange(8), -1])
        np.testing.assert_array_equal(counts.sum(axis=0), 136)
        for i, t in enumerate((1, 4, 16), 1):
            record = original[t-1]
            reached = record.awake + record.changes[np.arange(len(ARMS)), record.picks]
            np.testing.assert_allclose(copy[i], reached[[*range(8), ARMS.index("learned")]], atol=1e-12)

    def test_bank_excludes_oldest_error(self):
        w = np.array([[2., -2.], [2., -2.]])
        x = np.eye(2)
        y = np.array([0., 0.])
        bank = np.array([[0., 0., 0.], [-1., 0., 0.]])
        update, _, which, available = replay(w, w, x, y, np.zeros_like(w), bank)
        np.testing.assert_array_equal(which, [0, 1])
        np.testing.assert_array_equal(available, [[True, True], [False, True]])
        self.assertLess(update[0, 0], -.9)
        self.assertEqual(update[1, 0], 0.)

    def test_exam_examples(self):
        u = np.array([0., 1., -1., .3, .3, 0.])
        v = np.array([0., 0., 0., -.6, .22, -1.])
        np.testing.assert_array_equal(bg.criterion("majority", u, v), [1, 1, 0, 1, 1, 0])
        np.testing.assert_array_equal(bg.criterion("radius", u, v), [1, 0, 0, 1, 1, 0])
        np.testing.assert_array_equal(bg.criterion("deviation", u, v), [1, 0, 0, 1, 0, 1])
        self.assertFalse(set(bg.TRAIN).intersection(bg.EXAM))

    def test_evaluation_cannot_change_selection(self):
        with patch.object(bg, "block", wraps=bg.block) as blocks:
            rules, _, _ = bg.evolve(np.zeros(N_TOTAL), 12)
            self.assertEqual([call.args[1] for call in blocks.call_args_list],
                             [f for f in bg.TRAIN for _ in range(4)])
        with self.assertRaises(ValueError):
            bg.evaluate(rules.copy(), 100, 0)
        frozen = rules.copy()
        with patch.object(bg, "select", side_effect=AssertionError):
            baseline = bg.evaluate(rules, 100, 0)
            alternative = bg.evaluate(rules, 101, 0)
        np.testing.assert_array_equal(frozen, rules)
        self.assertFalse(np.array_equal(baseline["brier"], alternative["brier"]))

    def test_trial_and_retention_balance(self):
        result = bg.run()
        json.dumps(result, allow_nan=False)
        self.assertEqual(result["candidates_per_search"], 84)
        self.assertEqual(result["courses"], 48)
        self.assertFalse(result["meets"])
        for row in result["results"].values():
            score = np.array(row["brier"])
            self.assertEqual(len(set(score[:, 0])), 1)
            np.testing.assert_array_equal(score[6], score[7])
            np.testing.assert_allclose(np.array(row["hit"])[:, -1]
                                       + (np.array(row["repaired"])-row["lost"])/64,
                                       row["retained_hit"], atol=1.1e-6)
            self.assertLess(row["available"][bg.NAMES.index("bank_3")], 136)
            self.assertEqual(row["available"][bg.NAMES.index("selection_3")], 136)
            self.assertEqual(row["best_control"], "error")
        self.assertNotEqual(result["results"]["fresh"]["brier"][0][0],
                            result["results"]["continued"]["brier"][0][0])


if __name__ == "__main__":
    unittest.main()
