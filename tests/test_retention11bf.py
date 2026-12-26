"""Numerical, routing, accounting and end-to-end checks for the retention pilot."""
import unittest
import numpy as np

import study11bf as study
from vibeweights.retention11bf import choose, combine, empty, teach


class TestFactors(unittest.TestCase):
    def test_projected_step_against_dense_svd(self):
        rng = np.random.default_rng(885)
        dense = np.zeros((50, 50))
        state = empty()
        for i in range(13):
            x = rng.normal(size=50)
            x /= np.linalg.norm(x)
            probabilities = np.exp(6*x + dense @ x)
            delta = np.eye(50)[i] - probabilities / sum(probabilities)
            candidate = dense + np.outer(delta, x)/4
            u, d, vt = np.linalg.svd(candidate)
            dense = u[:, :4] @ np.diag(d[:4]) @ vt[:4]
            old = state[0] @ state[1]
            new = teach(state, [(x, i)], 4)
            np.testing.assert_array_equal(state[0] @ state[1], old)
            state = new
            np.testing.assert_allclose(state[0] @ state[1], dense, atol=1e-12, rtol=0.)

    def test_cooperation_is_not_averaging_logits(self):
        x = np.eye(50)[:1]
        factors = []
        for gain in (-20., -20., 60.):
            a = np.zeros((50, 1))
            a[0], a[1] = gain-6, -gain
            factors.append((a, x))
        matrices = [a @ b for a, b in factors]
        self.assertEqual(choose(x, matrices).item(), 1)
        for mean in (False, True):
            a, b = combine(factors, mean)
            np.testing.assert_allclose(a @ b, sum(matrices)/(3 if mean else 1))
            self.assertEqual(choose(x, [a @ b]).item(), 0)
        self.assertEqual(choose(x, [np.zeros((50, 50))]).item(), 0)

    def test_invalid_inputs(self):
        for matrix in (np.zeros((49, 50)), np.full((50, 50), np.nan)):
            with self.assertRaises(ValueError):
                choose(np.eye(50), [matrix])
        for x, label in ((np.full(50, np.inf), 1), (np.ones(50), -1)):
            with self.assertRaises(ValueError):
                teach(empty(), [(x, label)], 4)


class TestRetention(unittest.TestCase):
    def test_disjoint_sections(self):
        for seed in study.SEEDS:
            train, test = (study.sections(seed, phase) for phase in (False, True))
            for sections in (train, test):
                for i, group in enumerate(sections):
                    self.assertEqual(len(group), 32)
                    self.assertEqual({r.slot for r in group}, set(range(38+i, 50, 3)))
            for feature in (lambda r: r.request()[0], lambda r: r.args):
                self.assertTrue({feature(r) for r in sum(train, [])}.isdisjoint(
                                feature(r) for r in sum(test, [])))

    def test_real_private_copies(self):
        result = study._trial(12101)
        self.assertEqual(sum(r["correct"] for r in result["bb"]), 64)
        self.assertEqual([r["rank"] for r in result["donors"]], [4, 4, 4])
        self.assertEqual(len(result["trials"]), 3)
        for trial in result["trials"]:
            self.assertEqual(len(trial["arms"]), 5)
            for name, arm in trial["arms"].items():
                shared = name in ("joint", "sequential")
                self.assertEqual([r["params"] for r in arm],
                                 [1200]*3 if shared else [400, 800, 1200])
                for i, stage in enumerate(arm):
                    self.assertLessEqual(sum(stage["rank"]), 12)
                    for j, r in enumerate(stage["sections"]):
                        self.assertEqual(r["direct"], 32)
                        self.assertEqual(r["output"] + r["unavailable"], 32)
                        self.assertEqual(r["correct"], r["activated"])
                        self.assertEqual(r["since_section"] is not None,
                                         name != "joint" and j in trial["order"][:i])
                        for key, old in [("bb", result["bb"]),
                                         ("previous", arm[i-1]["sections"] if i else result["bb"])]:
                            self.assertEqual(old[j]["correct"] + r[key]["gained"] - r[key]["lost"],
                                             r["correct"])

    def test_threshold_strict_across_orders(self):
        def history(correct, lost):
            return [dict(correct=correct, lost=lost)]
        arms = dict(joint=history(62, 1), sequential=history(63, 2), mean=history(65, 1))
        run = dict(bb=[dict(correct=60)], trials=[dict(arms=arms)])
        self.assertTrue(study._clears(run, "mean"))
        for candidate in (history(64, 0), history(65, 2)):
            run["trials"] = [dict(arms=arms), dict(arms=dict(arms, mean=candidate))]
            self.assertFalse(study._clears(run, "mean"))


if __name__ == "__main__":
    unittest.main()
