import unittest

from vibeweights.invent11t import committee, propose, select
from scripts.tasks11r import partition

try:
    import numpy as np
except ImportError:
    np = None


class ProposeTests(unittest.TestCase):
    def test_history_novel_eligible_mutations_and_reproducibility(self):
        rows = [(10, 11, 12, 1, 4, 13, 14), (15, 16, 17, -1, 3, 18, 19)]
        history = [(rows[0], True), (rows[1], False)]
        eligible = lambda x: partition(x) == 'train'
        pairs, attempts = propose(19, history, eligible, 64)
        self.assertEqual((pairs, attempts), propose(19, history, eligible, 64))
        cases = [x for pair in pairs for x in pair]
        self.assertEqual(len(set(cases)), 128)
        self.assertFalse(set(cases) & set(rows))
        self.assertTrue(all(eligible(x) for x in cases))
        self.assertTrue(all(2 <= sum(a != b for a, b in zip(x, y)) <= 4 for x, y in pairs))
        self.assertGreaterEqual(attempts, 64)
        self.assertEqual(propose(1, [], eligible, 0), ([], 0))
        with self.assertRaises(RuntimeError):
            propose(1, history, lambda x: False, 1)


@unittest.skipIf(np is None, 'numpy unavailable')
class CommitteeTests(unittest.TestCase):
    def test_accuracy_diversity_and_deterministic_ties(self):
        y = np.array([[0, 0], [1, 1]])
        past = np.array([[[0, 0], [0, 0], [.6, .6]],
                         [[1, 1], [1, 1], [.4, .4]]], dtype=float)
        self.assertEqual(committee(past, y, 3), [0, 2, 1])
        self.assertEqual(committee(past, y, 0), [])
        with self.assertRaises(ValueError):
            committee(past, y + 2, 2)

    def test_consensus_exploration_and_split_coverage(self):
        probs = np.full((8, 3, 2, 2), .9)
        probs[1] = .51  # least confident unanimous candidate
        probs[2, 0, 0, 0] = .1
        probs[3, 0, 0, :] = .1
        probs[4, 0, :, :] = .1
        selected = select(probs, [0, 1, 2], 4)
        self.assertEqual(selected[0], 1)
        self.assertEqual(set(selected[1:]), {2, 3, 4})
        self.assertEqual(select(probs, [0, 1, 2], 4), selected)
        self.assertEqual(select(probs, [0, 1, 2], 0), [])
        self.assertEqual(select(probs, [0, 1, 2], 1, False), [4])
        with self.assertRaises(ValueError):
            select(probs, [0, 0], 1)
        probs[0, 0, 0, 0] = float('nan')
        with self.assertRaises(ValueError):
            select(probs, [0], 1)
