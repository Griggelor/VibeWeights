"""Private learning, provenance, independent physical oracle and budget checks."""
import json
import unittest
from unittest.mock import patch

import numpy as np

import study11be as be
from quantum11ba import matrices
from vibeweights.learning11be import ARMS, SIGNALS, course, propose


class LearningTest(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(815)
        self.w = rng.normal(size=3)
        self.x = rng.normal(size=(16, 3))
        self.y = rng.integers(0, 2, 16)
        self.q = rng.normal(size=(16, 2, 3))

    def test_oracle_and_subject_split(self):
        self.assertTrue(set(sum(be.DEV, ())).isdisjoint(sum(be.TEST, ())))
        points = np.random.default_rng(13).uniform(-1, 1, (20, 2))
        subjects = np.arange(20) % 2
        for angle in (.03, -.64):
            rotated = points.copy()
            rotated[:, 0] += angle  # independent period handling in density matrices
            values = matrices(rotated)
            for pair in be.DEV + be.TEST:
                expected = [v[pair[j]-38] > be.SCALES[pair[j]-38][0]
                            for j, v in zip(subjects, values)]
                np.testing.assert_array_equal(be.truth(pair, points, subjects, angle), expected)

    def test_future_cannot_change_past(self):
        ref = course(self.w, self.x, self.y, self.q, 9)
        self.y[4:] = 1 - self.y[4:]
        self.x[4:] *= -1
        self.q[4:] *= -1
        other = course(self.w, self.x, self.y, self.q, 9)
        for a, b in zip(ref[:4], other[:4]):
            for key, value in vars(a).items():
                np.testing.assert_array_equal(value, getattr(b, key))
        self.assertFalse(np.array_equal(ref[4].awake, other[4].awake))

    def test_wake_matches_scalar_logistic_update_and_is_immutable(self):
        for a in (self.w, self.x, self.y, self.q):
            a.setflags(write=False)
        history = course(self.w, self.x, self.y, self.q, 31)
        w = self.w.copy()
        for i, record in enumerate(history):
            p = 1 / (1 + np.exp(-w.dot(self.x[i])))
            w += 1.2 * (self.y[i] - p) * self.x[i]
            np.testing.assert_allclose(record.awake[0], w)
            np.testing.assert_array_equal(record.changes[:, 0], 0)
            np.testing.assert_array_equal(record.picks[:8], np.arange(8))

    def test_wrong_assignment_is_an_actual_intervention(self):
        changes, _, _, _, _ = propose(self.w[None], self.x, self.y, self.q[0], 4)
        self.assertFalse(np.allclose(changes[0, 5], changes[0, 6]))
        self.assertFalse(np.allclose(changes[0, 5], changes[0, 7]))
        same = np.repeat(self.q[0, :1], 2, axis=0)
        changes, _, _, _, _ = propose(self.w[None], self.x, self.y, same, 4)
        np.testing.assert_array_equal(changes[0, 5], changes[0, 6])

    def test_strategy_and_control_are_separate(self):
        skew = np.zeros(15)
        skew[SIGNALS.index("swapped")] = 10
        skew.setflags(write=False)
        for record in course(self.w, self.x, self.y, self.q, 2, skew):
            self.assertEqual(record.picks[ARMS.index("learned")], SIGNALS.index("swapped"))
            self.assertNotEqual(record.picks[ARMS.index("without_swap")], SIGNALS.index("swapped"))
            self.assertEqual(record.picks[2], 2)

    def test_invalid_budget_and_values(self):
        with self.assertRaises(ValueError):
            course(self.w, self.x, self.y[:-1], self.q, 1)
        self.q[-1, 0, 0] = np.inf
        with self.assertRaises(ValueError):
            course(self.w, self.x, self.y, self.q, 1)
        self.y[0] = -1
        with self.assertRaisesRegex(ValueError, "observation"):
            course(self.w, self.x, self.y, self.q, 1)

    def test_invalid_parent_or_extension_stops_trial(self):
        original = be.Path.read_bytes
        for target in ("protected.json", "extension.json"):
            def read(path):
                return original(path) + (b" " if path.name == target else b"")
            with patch.object(be.Path, "read_bytes", read), self.assertRaises(ValueError):
                be.sensors()

    def test_full_path(self):
        result = be.run()
        json.dumps(result, allow_nan=False)
        self.assertEqual(result["checkpoints"], (0, 1, 4, 16))
        self.assertFalse(result["adopted"])
        for row in result["report"].values():
            self.assertEqual(sum(row["picks"]), 24*16)
            self.assertEqual(sum(row["question"]), 24*16)
            self.assertGreater(min(row["question"]), 0)
            self.assertEqual(len(set(row["brier"][0])), 1)
            # After one example the second subject has had no update at any depth.
            self.assertEqual(row["unchanged"], 24*64)
            self.assertEqual(row["corrected"] + row["harmed"] + row["confidence_only"] + row["unchanged"],
                             24*16*128)
            self.assertAlmostEqual(row["depth_hit"][2] - row["depth_hit"][0],
                                   (row["corrected"] - row["harmed"]) / (24*16*128))
            self.assertEqual(row["learned"]["best"], "error")
            self.assertFalse(row["learned"]["meets"])
            self.assertFalse(row["dream"]["meets"])


if __name__ == "__main__":
    unittest.main()
