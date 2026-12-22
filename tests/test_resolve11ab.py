import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.resolve11ab import plan, majority, needs_third


@unittest.skipIf(np is None, 'optional NumPy')
class ResolveTest(unittest.TestCase):
    def test_conflict_requires_third(self):
        p = [[.1, .9], [.2, .8]]
        self.assertTrue(needs_third(0, p, [0, 1]))
        self.assertFalse(needs_third(0, p, [1, 1]))
        self.assertEqual(majority(0, p + [[.3, .7]], [0, 1, 1]), 1)

    def test_error_positions_and_replanning(self):
        fresh = np.array([[.01, .99], [.1, .9], [.2, .8], [.3, .7]])
        familiar = fresh.copy(); y = np.ones(4, int)
        for pos in (0, 1):
            result = plan(0, fresh, familiar, y, y, pos)
            self.assertEqual(len(result['journal']), 3)
            self.assertEqual(result['choice'], 1)
        clean = plan(0, fresh, familiar, y, y)
        self.assertEqual(len(clean['journal']), 2)
        forced = plan(0, fresh, familiar, y, y, 2, policy='always')
        self.assertEqual(forced['choice'], 1)
        withdrawn = plan(0, fresh, familiar, y, y, omit_first=True)
        self.assertNotEqual(clean['journal'][0][:2], withdrawn['journal'][0][:2])
        self.assertEqual(withdrawn['choice'], 1)


if __name__ == '__main__':
    unittest.main()
