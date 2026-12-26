import unittest

import numpy as np

from retain11bn import decision, divergence
from vibeweights.retain11bn import retain
from vibeweights.sensor11bm import Sensor


class Retention(unittest.TestCase):
    def setUp(self):
        self.hidden = np.eye(480, 2, dtype="f"), np.zeros(2, "f")
        self.base = Sensor((*self.hidden, np.zeros((2, 2), "f"), np.zeros(2, "f")))
        self.new = Sensor((*self.hidden, np.eye(2, dtype="f"), np.ones(2, "f")))
        self.reserve = np.zeros((250, 480), dtype="f")

    def test_constant_tones_penalize_only_bias(self):
        # Three features. One direction with three times the mean eigenvalue.
        result = retain(self.base, self.new, self.reserve)
        np.testing.assert_array_equal(result.weights[2], np.eye(2))
        np.testing.assert_array_equal(result.weights[3], [.25, .25])
        np.testing.assert_array_equal(self.new.weights[3], [1., 1.])
        self.assertFalse(result.weights[2].flags.writeable)
        self.assertIs(retain(self.base, self.base, self.reserve), self.base)

    def test_saturated_old_voters_have_no_influence(self):
        # Only the zero input has uncertain output. The other group has p=(1,0).
        base = Sensor((*self.hidden, np.array([[200, -200], [0, 0]], "f"), np.zeros(2, "f")))
        new = Sensor((*self.hidden, base.weights[2], np.ones(2, "f")))
        self.reserve[:200, 0] = 1
        result = retain(base, new, self.reserve)
        np.testing.assert_array_equal(result.weights[3], [.25, .25])
        self.reserve[:, 0] = 1
        self.assertIs(retain(base, new, self.reserve), new)

    def test_independent_inputs_and_invalid_data(self):
        other = Sensor((self.hidden[0], np.ones(2, "f"), *self.new.weights[2:]))
        with self.assertRaises(ValueError):
            retain(self.base, other, self.reserve)
        with self.assertRaises(ValueError):
            retain(self.base, self.new, self.reserve[:249])
        self.reserve[0, 0] = np.nan
        with self.assertRaises(ValueError):
            retain(self.base, self.new, self.reserve)

    def test_soft_drift_despite_same_decision(self):
        p, q = np.array([[.75, .25]]), np.array([[.5, .5]])
        self.assertAlmostEqual(divergence(p, q), .75*np.log(1.5) + .25*np.log(.5))
        self.assertEqual(divergence(p, p), 0)

    def test_decision_preserves_gross_loss_limit(self):
        totals = {d: [dict(new=[n, 0], old=[0, losses]) for n, losses in
                      [(10, 4), (10, 6), (8, 3), (9, 3)]] for d in (0, 20, 40)}
        self.assertEqual(decision(totals), dict(half=False, projection=True, prefer_projection=True))
        totals[40][3]["old"] = [5, 5]
        self.assertFalse(decision(totals)["projection"])
        totals[40][3]["old"] = [4, 4]
        self.assertTrue(decision(totals)["projection"])
        self.assertFalse(decision(totals)["prefer_projection"])


if __name__ == "__main__":
    unittest.main()
