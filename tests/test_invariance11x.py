import unittest

try:
    import numpy as np
    from vibeweights.invariance11x import candidates, projection, register, train
    from vibeweights.neural11q import Network
except ImportError:
    np = None


@unittest.skipIf(np is None, 'numpy is optional')
class InvarianceTests(unittest.TestCase):
    def test_raw_proposals_and_projection(self):
        rng = np.random.default_rng(42)
        x = rng.integers(3, 26, (500, 7)).astype(float)
        x[:, 3] = rng.choice([-1, 1], len(x))
        x[:, 4] = rng.integers(1, 9, len(x))
        u = candidates(x)[0]
        np.testing.assert_array_equal(u, [1, 1, 1, 0, 0, 1, 1])
        np.testing.assert_allclose(projection(u) @ u, 0, atol=1e-12)
        self.assertTrue(all(v[3] == 0 for v in candidates(x)))

    def test_registered_query_and_exact_restart(self):
        rng = np.random.default_rng(7)
        x = rng.normal(size=(100, 7))
        y = np.column_stack((x[:, 0] > x[:, 1], x[:, 2] > 0)).astype(float)
        schedule = np.array([rng.integers(0, 100, 16) for _ in range(10)])
        matrix = np.eye(7)
        warm, _, mapping = train(9, x, y, matrix, schedule, 4)
        ids, changed, a, b = register(warm, x, np.ones(7), mapping, 12)
        self.assertEqual(len(set(ids)), 12)
        np.testing.assert_allclose(changed, x[ids] + 5)
        self.assertEqual(a.shape, b.shape)
        full, _, _ = train(9, x, y, matrix, schedule, 10)
        resumed, _, _ = train(9, x, y, matrix, schedule, 10, warm.state())
        self.assertEqual(full.state(), resumed.state())
        self.assertGreater(np.max(np.abs(full.predict(x) - Network(7, 1, 9, 24).predict(x))), 1e-5)


if __name__ == '__main__':
    unittest.main()
