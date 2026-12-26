import unittest

import numpy as np
from vibeweights.sensor11bm import Sensor
from vibeweights.voices11bm import choose, fraction


class VoicesTest(unittest.TestCase):
    def setUp(self):
        # The baseline chooses digit one on positive inputs. A quarter update
        # flips only the small positives, while one half also flips 0.4.
        a = np.ones((1,1), dtype="f")
        b = np.zeros(1, dtype="f")
        w = np.zeros((1, 10), dtype="f")
        w[0, 1] = 1
        self.ear = Sensor((a, b, w, np.zeros(10, dtype="f")))
        self.new = Sensor((a, b, w, np.eye(10, dtype="f")[0]))
        self.reserve = -np.ones((250,1))
        self.audio = np.full((100,1), .1)
        self.audio[:60] = -1
        self.votes = np.zeros((100,10))
        self.votes[:,0] = 1

    def choice(self):
        model, info = choose(self.ear, self.new, self.reserve, self.audio, self.votes)
        self.assertEqual(model.weights[-1][0], info["quarters"]/4)
        return info["quarters"]

    def test_tie_and_reserve_budget(self):
        self.assertEqual(self.choice(), 1)
        self.reserve[0] = .1
        self.assertEqual(self.choice(), 1)
        self.reserve[1] = .1
        self.assertEqual(self.choice(), 0)

    def test_gain_and_agreement_cutoffs(self):
        self.audio[59] = .1
        self.assertEqual(self.choice(), 0)
        self.audio[:98] = -1
        self.assertEqual(self.choice(), 1)
        self.audio[98] = -1
        self.assertEqual(self.choice(), 0)

    def test_confidence_count_and_best_feasible_step(self):
        self.votes[:30] = .1
        self.votes[-20:] = .1
        self.assertEqual(self.choice(), 1)
        self.votes[79] = .1
        self.assertEqual(self.choice(), 0)
        self.votes[:] = np.eye(10)[0]
        self.audio[-5:] = .4
        self.assertEqual(self.choice(), 2)
        self.reserve[:2] = .4
        self.assertEqual(self.choice(), 1)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            fraction(self.ear, self.new, 5)
        with self.assertRaises(ValueError):
            choose(self.ear, self.new, self.reserve[:-1], self.audio, self.votes)
        self.votes[0, 1] = np.nan
        with self.assertRaises(ValueError):
            self.choice()
