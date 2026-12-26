import unittest
from unittest.mock import patch

import numpy as np

from vibeweights.expert11bn import Specialist
from vibeweights.hearing11bo import extract, reserve_threshold, shifted
from vibeweights.population11bn import Population
from vibeweights.sensor11bm import Sensor, assimilate, unpack


class HearingCalibration(unittest.TestCase):
    def setUp(self):
        self.new = np.zeros((200, 480))
        self.old = np.zeros((250, 480))
        self.old[:, 0] = np.arange(250)

    def test_only_held_out_scores_enter_maximum(self):
        # The largest score is 99 + 200, in fold two. Scoring that gate
        # on its own training rows would instead give 249 + 200.
        observed = []

        def fit(new, old):
            np.testing.assert_array_equal(new, self.new)
            holdout = sorted(set(range(250)) - set(old[:, 0]))
            self.assertEqual(len(old), 200)
            self.assertEqual(len(holdout), 50)
            observed.extend(holdout)
            gate = np.zeros(481, dtype=np.float32)
            gate[0] = 1
            if 50 in holdout:
                gate[-1] = 200
            return gate

        with patch("vibeweights.hearing11bo.boundary", side_effect=fit):
            self.assertEqual(reserve_threshold(self.new, self.old), 299)
        self.assertEqual(sorted(observed), list(range(250)))

    def test_floor_dimensions_and_invalid_inputs(self):
        self.new[:, 0] = -1
        self.old[:, 0] = 1
        self.assertEqual(reserve_threshold(self.new, self.old), 0)
        with self.assertRaises(ValueError):
            reserve_threshold(self.new, self.old[:-1])
        with self.assertRaises(ValueError):
            reserve_threshold(self.new[:-1], self.old)
        self.old[0, 0] = np.nan
        with self.assertRaises(ValueError):
            reserve_threshold(self.new, self.old)

    def test_compiled_boundary_extraction_and_reinsertion(self):
        base = unpack(assimilate((np.zeros((480, 80)), np.zeros(80),
                                  np.zeros((80, 10)), np.eye(10)[0])))
        expert = Sensor((*base.weights[:3], np.eye(10, dtype=np.float32)[1]))
        gate = np.zeros(481, dtype=np.float32)
        gate[0] = 1
        original = Specialist(base, expert, gate)
        for t in (np.nan, np.inf, -1):
            with self.assertRaises(ValueError):
                shifted(original, t)
        candidate = shifted(original, .25)
        samples = self.old[:3].copy()
        samples[:, 0] = [.125, .25, .375]
        self.assertTrue(original.choose(samples).all())
        portable = Specialist.decode(candidate.encode())
        self.assertEqual(portable.choose(samples).tolist(), [False, False, True])
        population = Population(base)
        root = population.encode()
        key = population.add(candidate)
        blob = population.encode()
        restored = Population.decode(blob)
        self.assertEqual(restored.predict(samples)[0].argmax(1).tolist(), [0, 0, 1])
        self.assertEqual(extract(restored, key), portable.encode())
        restored.forget(key)
        with self.assertRaises(ValueError):
            extract(restored, key)
        self.assertEqual(restored.encode(), root)
        restored.add(portable)
        self.assertEqual(restored.encode(), blob)
