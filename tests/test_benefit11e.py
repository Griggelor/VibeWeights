"""Boundary and reversibility tests for the PT11E peer benefit estimate."""
import unittest

from vibeweights.benefit11e import score, use_peer


class BenefitTests(unittest.TestCase):
    def test_extremes_and_ties(self):
        y = [0, 1]*4
        wrong = [1, 0]*4
        self.assertEqual(score(y, wrong, y), -8_000_000_000)
        self.assertEqual(score(wrong, y, y), 8_000_000_000)
        self.assertEqual(score(wrong, wrong, y), 0)
        self.assertEqual(score([.5]*8, y, y), 2_000_000_000)

    def test_sum_before_rounding(self):
        # Each individual gain equals 0.4 scaled units.
        self.assertEqual(score((.00002,)*8, (0,)*8, (0,)*8), 3)
        self.assertEqual(score((0,)*8, (.00002,)*8, (0,)*8), -3)

    def test_three_round_delay_and_strict_threshold(self):
        gains = [12_000_000, 12_000_000]
        for n in range(3):
            self.assertFalse(use_peer(gains[:n]))
        self.assertFalse(use_peer(gains + [0]))
        self.assertTrue(use_peer(gains + [1]))
        self.assertFalse(use_peer([0, 0, 0]))

    def test_majority_and_total_include_negative_feedback(self):
        self.assertFalse(use_peer([100_000_000, -1, 0]))
        self.assertFalse(use_peer([20_000_000, 20_000_000, -16_000_000]))
        self.assertTrue(use_peer([20_000_000, 20_000_000, -15_999_999]))

    def test_late_return_on_same_history(self):
        history = [15_000_000]*3
        self.assertTrue(use_peer(history))
        history.append(-50_000_000)
        self.assertFalse(use_peer(history))
        history.extend([15_000_000]*2)
        self.assertFalse(use_peer(history))
        history.append(15_000_000)
        self.assertTrue(use_peer(history))
        self.assertEqual(history, [15_000_000]*3 + [-50_000_000] + [15_000_000]*3)

    def test_no_partial_or_invalid_evidence(self):
        y = [0]*8
        for bad in (None, y[:7], y+[1], [True]*8, [float("nan")]*8,
                    [float("inf")]*8, [-.1]*8, [1.01]*8):
            with self.assertRaises(ValueError):
                score(bad, y, y)
            with self.assertRaises(ValueError):
                score(y, bad, y)
        for bad in ([1.]*8, [False]*8, [2]*8, y[:7]):
            with self.assertRaises(ValueError):
                score(y, y, bad)
        for bad in (None, [True], [1.], [8_000_000_001], [-8_000_000_001]):
            with self.assertRaises(ValueError):
                use_peer(bad)
