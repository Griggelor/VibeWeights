import json
import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.switch11ab import select, vote, decide, replay


@unittest.skipIf(np is None, 'optional NumPy')
class SwitchTest(unittest.TestCase):
    def test_requires_two_independent_supporting_answers(self):
        p = [[.1, .9], [.2, .8]]
        self.assertEqual(decide(0, p, [1, 1], 'confirm'), 1)
        self.assertEqual(decide(0, p, [1, 0], 'confirm'), 0)
        self.assertEqual(decide(0, p[:1], [1], 'confirm'), 0)
        self.assertEqual(vote([.5, .5], 1, 0), None)

    def test_query_and_reconstruction(self):
        p = np.array([[.4, .5], [.1, .9], [.2, .8]])
        self.assertEqual(select(p, 0), 1)
        self.assertEqual(select(p, 0, [1]), 2)
        state = replay(0, p, [1, 1, 1])
        self.assertEqual(state, json.loads(json.dumps(state)))
        self.assertEqual(replay(0, p, [1, 1, 1], omit=0), replay(0, p[1:], [1, 1]))
        self.assertEqual(decide(0, p[:2], [1, 1], 'context'), 0)
        self.assertEqual(decide(0, p[:2], [1, 1], 'error'), 1)


if __name__ == '__main__':
    unittest.main()
