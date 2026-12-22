import json
import unittest

from vibeweights.invent11s import Selector, propose
from scripts.tasks11r import partition

try:
    import numpy as np
except ImportError:
    np = None


class ProposeTests(unittest.TestCase):
    def test_pairs_are_novel_eligible_and_deterministic(self):
        old = (10, 11, 12, 1, 4, 13, 14)
        history = [(old, True)]
        eligible = lambda x: partition(x) == 'train'
        pairs, attempts = propose(42, history, eligible, 100)
        self.assertEqual((pairs, attempts), propose(42, history, eligible, 100))
        cases = [x for pair in pairs for x in pair]
        self.assertEqual(len(set(cases)), 200)
        self.assertNotIn(old, cases)
        self.assertTrue(all(eligible(x) for x in cases))
        self.assertTrue(all(sum(a != b for a, b in zip(x, y)) == 1 for x, y in pairs))
        self.assertGreaterEqual(attempts, 100)
        self.assertEqual(propose(1, [], eligible, 0), ([], 0))
        with self.assertRaises(RuntimeError):
            propose(1, [], lambda x: False, 1)


@unittest.skipIf(np is None, 'numpy unavailable')
class SelectorTests(unittest.TestCase):
    def test_modes_feedback_and_roundtrip(self):
        pairs, _ = propose(2, [], lambda x: True, 12)
        votes = np.full((12, 2, 2, 2), 0.5)
        votes[5, 0] = [1, 0]
        votes[5, 1] = [0, 1]
        sel = Selector('disagree')
        self.assertEqual(sel.rank(1, pairs, votes, [], 1)[0], [5])
        sel = Selector('history')
        self.assertIn(5, sel.rank(1, pairs, votes, [(pairs[5][0], True)], 1)[0])
        for mode in Selector.MODES:
            sel = Selector(mode)
            ids, features = sel.rank(3, pairs, votes, [], 4)
            self.assertEqual(len(set(ids)), 4)
            sel.feedback(features, 0.8)
            state = json.loads(json.dumps(sel.state()))
            restored = Selector.restore(state)
            self.assertEqual(sel.rank(3, pairs, votes, [], 4), restored.rank(3, pairs, votes, [], 4))
            state['value']['coefficients'][0] = 999
            self.assertNotEqual(restored.state()['value']['coefficients'][0], 999)

    def test_gain_learns_feedback(self):
        pairs, _ = propose(8, [], lambda x: True, 2)
        votes = np.full((2, 2, 2, 2), .5)
        votes[0, 0], votes[0, 1] = [1, 0], [0, 1]
        sel = Selector('gain')
        ids, features = sel.rank(1, pairs, votes, [], 2)
        self.assertEqual(ids[0], 0)
        for _ in range(20):
            sel.feedback([features[0]], -1)
            sel.feedback([features[1]], 1)
        self.assertEqual(sel.rank(1, pairs, votes, [], 1)[0], [1])
