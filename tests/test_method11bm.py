"""Independent checks for six-weight transfer and the reply-cost model."""
import unittest

from method11bm import donor, isolated_source, paired, play, recipient, restart, shipping, summary


class MethodTransfer(unittest.TestCase):
    def test_only_prior_crosses(self):
        prior, cost = donor(5)
        self.assertEqual(len(prior), 6)
        self.assertAlmostEqual(sum(prior), 1.)
        self.assertTrue(192 <= cost <= 384)
        self.assertNotIn("def donor(", isolated_source())
        self.assertEqual(restart(5, prior), recipient(5, list(prior)))
        with self.assertRaises(ValueError):
            recipient(1, list(prior) + [1.])
        with self.assertRaises(ValueError):
            recipient(1, [1.] * 6)

    def test_paired_counterexample(self):
        result = paired([1, 0, -1, 2] * 8)
        self.assertEqual((result["wins"], result["ties"], result["losses"]), (16, 8, 8))
        self.assertEqual(result["mean"], .5)
        self.assertLess(result["interval"][0], .5)
        with self.assertRaises(ValueError):
            summary([{}] * 31)

    def test_real_dialog_including_boundary(self):
        # Both, neither, only postage and only free-shipping threshold close.
        rows = [(24, 0, 24), (24, 1, 25), (11, 0, 12), (78, 20, 78)]
        actions, costs = play(rows, 62, dialog=True)
        self.assertEqual(costs[:2], [1, 2])
        self.assertEqual(costs[2], 1 if actions[2] == "porto" else 2)
        self.assertEqual(costs[3], 1 if actions[3] == "freigrenze" else 2)

    def test_random_mechanisms_and_replay(self):
        for j in range(4):
            cases = shipping(11, j)
            self.assertEqual(cases, shipping(11, j))
            self.assertNotEqual(cases, shipping(12, j))
            self.assertEqual(len(cases), 96)
            self.assertTrue(any(c > 0 and x < f for x, c, f in cases))
            self.assertTrue(all(0 <= c <= 20 and 0 <= f <= 100 for _, c, f in cases))
        with self.assertRaises(ValueError):
            shipping(3, 4)
