import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.dream11y import attribution, select_challenges


class Fixed:
    def __init__(self, values):
        self.values = np.asarray(values, dtype=float)

    def predict(self, x):
        return self.values[np.asarray(x[:, 0], dtype=int)]


@unittest.skipIf(np is None, "optional NumPy")
class DreamTest(unittest.TestCase):
    def test_selection_is_deterministic_and_sensitive_to_sharing(self):
        x = np.arange(8, dtype=float)[:, None]
        old = [Fixed(np.zeros((8, 2)))]
        changed = np.zeros((8, 2))
        changed[2:4] = 1
        candidate = [Fixed(changed)]
        a, b = select_challenges(old, x, 2, np.random.default_rng(42), candidate)
        c, d = select_challenges(old, x, 2, np.random.default_rng(42), candidate)
        self.assertEqual(set(a), {2, 3})
        np.testing.assert_array_equal(a, c)
        np.testing.assert_array_equal(b, d)
        self.assertEqual(len(set(b)), 2)
        with self.assertRaises(ValueError):
            select_challenges(old, x, 3, np.random.default_rng(1))

    def test_attribution_separates_weight_and_route_changes(self):
        x = np.arange(4, dtype=float)[:, None]
        y = np.ones((4, 2))
        orig = [Fixed(np.ones((4, 2))), Fixed(np.zeros((4, 2)))]
        a = np.ones((4, 2)); a[:2] = 0
        b = np.ones((4, 2)); b[2:] = 0
        result = attribution(orig, [Fixed(a), Fixed(b)], 0, 1, x, y)
        self.assertEqual(result['weights'], dict(lost=1, gained=0))
        self.assertEqual(result['routing'], dict(lost=1, gained=1))
        self.assertEqual(result['original'], 2)
        self.assertEqual(result['routed'], 1)


if __name__ == '__main__':
    unittest.main()
