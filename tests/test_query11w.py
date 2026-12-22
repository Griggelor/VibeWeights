import unittest

from vibeweights.query11w import choose, disagreement, split_score


class SelectionTests(unittest.TestCase):
    def test_joint_split_distinguishes_correlations(self):
        # Equal endpoint marginals, but a joint answer splits four explanations.
        paired = [[0, 0], [0, 0], [1, 1], [1, 1]]
        crossed = [[0, 0], [0, 1], [1, 0], [1, 1]]
        self.assertEqual(disagreement(paired), disagreement(crossed))
        self.assertGreater(split_score(crossed), split_score(paired))
        self.assertEqual(choose('split', [paired, crossed], [0, 1], 0, 0), 1)
        self.assertEqual(choose('disagree', [paired, crossed], [0, 1], 0, 0), 0)

    def test_controls_and_unanimity(self):
        votes = [[[0, 0], [0, 0]], [[0, 1], [1, 0]]]
        self.assertEqual(split_score(votes[0]), 0)
        self.assertEqual(choose('fixed', votes, [4, 5], 5, 0), 1)
        self.assertEqual(choose('random', votes, [4, 5], 0, 1), 1)
        with self.assertRaises(ValueError):
            choose('bad', votes, [4, 5], 0, 0)
