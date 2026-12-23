import json
import unittest

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest('optional NumPy')

from vibeweights.agency11aq import Depth


def cases(n=200):
    rng = np.random.default_rng(42)
    hard = np.arange(n) % 2 == 0
    initial = np.where(hard, rng.uniform(.7, .9, n), rng.uniform(.05, .15, n))
    paths = np.broadcast_to(initial[:, None, None], (n, 6, 32)).copy()
    paths[hard, -1, :] = 0
    return paths, np.zeros((n, 32)), hard


class DepthTests(unittest.TestCase):
    def test_delayed_gain_and_selectivity(self):
        p, y, hard = cases()
        d = Depth().fit(p, y)
        chosen = d.choose(p)
        self.assertGreater(np.mean(chosen[hard] == 6), .95)
        self.assertGreater(np.mean(chosen[~hard] == 1), .9)
        self.assertTrue(d.more(p[hard, :1], 6).all())
        self.assertLess(np.mean(d.more(p[~hard, :1], 6)), .1)
        self.assertFalse(d.more(p[:, :6], 6).any())
        self.assertTrue((d.choose(p[:, :3]) == 1).all())

    def test_no_future_access_and_restart(self):
        p, y, _ = cases()
        d = Depth().fit(p, y)
        chosen = d.choose(p)
        modified = p.copy()
        for row, depth in enumerate(chosen):
            modified[row, depth:] = np.nan
        np.testing.assert_array_equal(d.choose(modified), chosen)
        saved = json.loads(json.dumps(d.save(), allow_nan=False))
        restored = Depth.load(saved)
        self.assertEqual(restored.save(), saved)
        np.testing.assert_array_equal(restored.choose(p), chosen)
        self.assertEqual(restored.more(p[:0, :1], 6).shape, (0,))

    def test_validation(self):
        p, y, _ = cases()
        d = Depth()
        with self.assertRaises(ValueError):
            d.choose(p)
        with self.assertRaises(ValueError):
            d.fit(p, y[:, :31])
        with self.assertRaises(ValueError):
            Depth(-1)
        d.fit(p, y)
        for budget in (0, 7, 1.5, True):
            with self.assertRaises(ValueError):
                d.more(p[:, :1], budget)
        with self.assertRaises(ValueError):
            Depth.load({'version': 1, 'cost': 0, 'models': [[], [{}]]})


if __name__ == '__main__':
    unittest.main()
