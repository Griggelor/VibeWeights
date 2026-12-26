import unittest
from itertools import combinations
from types import SimpleNamespace

import numpy as np

from inquiry11bn import exchange, summary
from vibeweights.inquiry11bn import inquire, learn
from vibeweights.pairguard11bm import guarded
from vibeweights.sensor11bm import Sensor


class Inquiry(unittest.TestCase):
    def setUp(self):
        self.x = np.eye(10)[np.arange(300) % 10]
        self.y = self.x.copy()
        self.y[0] = self.x[1]
        self.y[[2, 3]] = self.x[[3, 2]]
        self.y[2, [3, 4]] = [.8, .2]

    def test_support_before_confidence_and_answers_only_on_request(self):
        calls = []
        votes, ids = inquire(self.x, self.y, lambda i: calls.append(i) or 8, budget=2)
        self.assertEqual(ids, (3, 2))
        self.assertEqual(calls, [3, 2])
        expected = np.eye(10)[np.arange(300) % 10]
        expected[[2, 3]] = expected[8]
        np.testing.assert_array_equal(votes, expected)
        np.testing.assert_array_equal(self.x, np.eye(10)[np.arange(300) % 10])
        for rng in (None, np.random.default_rng(42)):
            _, ids = inquire(self.x, self.y, lambda i: 0, random=rng)
            self.assertEqual(sorted(ids), [0, 2, 3])

    def test_veto_and_limits(self):
        for b in (-1, 301, True, 1.):
            with self.assertRaises(ValueError):
                inquire(self.x, self.y, self.fail, budget=b)
        for label in (-1, 10, True, 1., None):
            with self.assertRaises(ValueError):
                inquire(self.x, self.y, lambda _: label)
        self.assertEqual(inquire(self.x, self.y, self.fail, budget=0)[1], ())
        self.assertEqual(inquire(self.x, self.x, self.fail)[1], ())
        swapped = self.x.copy()
        swapped[:, [2, 3]] = swapped[:, [3, 2]]
        self.assertEqual(inquire(self.x, swapped, self.fail), (None, ()))
        swapped[1, 0] = np.nan
        with self.assertRaises(ValueError):
            inquire(self.x, swapped, self.fail)

    def test_new_swap_positions_preserve_each_pool(self):
        y = np.arange(300) % 10
        take = exchange(y, 3, 7, 40, np.random.default_rng(1))
        for lo, hi, n in [(0, 200, 8), (200, 300, 4)]:
            p = take[lo:hi]
            self.assertEqual(sorted(p), list(range(lo, hi)))
            changed = y[p][y[p] != y[lo:hi]]
            self.assertEqual(sorted(changed), [3]*n + [7]*n)
        with self.assertRaises(ValueError):
            exchange(y, 0, 0, 20, np.random.default_rng(1))

    def test_zero_budget_reproduces_bm_including_update(self):
        # The eye correctly recognizes 0 where the ear weakly favors 1.
        def sensor(width):
            return Sensor((np.eye(width, 10, dtype='f'), np.zeros(10, 'f'),
                           np.eye(10, dtype='f') * 8, np.zeros(10, 'f')))
        pocket = SimpleNamespace(_sensors={"digits": sensor(196), "speech": sensor(480)})
        images = np.eye(196)[np.arange(300) % 10]
        audio = np.eye(480)[np.arange(300) % 10]
        reserve = audio[:250].copy()
        audio[::20, 1] = 1.01
        expected, info = guarded(pocket, audio, images, reserve)
        self.assertGreater(info["quarters"], 0)
        model, step, asked = learn(pocket, audio, images, reserve, self.fail, budget=0)
        self.assertEqual((step, asked), (info["quarters"], ()))
        np.testing.assert_array_equal(model.scores(audio), expected.scores(audio))

        # A different answer for the same disputed sounds must change the outcome.
        refused, step, asked = learn(pocket, audio, images, reserve, lambda _: 1, budget=15)
        self.assertEqual(step, 0)
        self.assertIs(refused, pocket._sensors["speech"])
        self.assertEqual(len(asked), 15)

    def test_class_damage_cannot_hide_behind_pair_gain(self):
        rows = []
        for dose in (0, 20, 40):
            pairs = list(combinations(range(10), 2)) if dose else [(-1, -1)]
            for seed, i, j in [(s, i, j) for s in range(1, 7) for i, j in pairs]:
                for arm in range(4):
                    row = [0]*30
                    row[:4] = seed, dose, i, j
                    row[6] = arm
                    row[11] = 2
                    if dose and arm < 3:
                        row[13], row[16] = 2, 1
                    rows.append(row)
        result = summary(rows)
        self.assertTrue(result["passed"])
        self.assertEqual(result["totals"][20][1]["hurt"], 270)
        rows[-1][18] = 1
        self.assertFalse(summary(rows)["passed"])
        with self.assertRaises(RuntimeError):
            summary(rows[:-1])
        with self.assertRaises(RuntimeError):
            summary(rows[:-1] + [rows[0]])


if __name__ == "__main__":
    unittest.main()
