import unittest

try:
    import numpy as np
    from vibeweights.rare11z import fit, predict, select
except ImportError:
    np = None


@unittest.skipIf(np is None, 'NumPy unavailable')
class RareInquiry(unittest.TestCase):
    class Base:
        def _forward(self, x):
            x = np.asarray(x)
            return None, (x[:, :1] - x[:, 1:2])

        def predict(self, x):
            h = self._forward(x)[1][:, 0]
            return np.column_stack((1/(1+np.exp(-h)), 1/(1+np.exp(h))))

    def setUp(self):
        self.base = self.Base()
        self.x = np.array([[i, i+1, 0] for i in range(64)], float)

    def test_query_budget_and_determinism(self):
        for mode in ('random', 'discrimination', 'agreement', 'collision'):
            a = select(self.x, self.base, 4, mode, 16)[0]
            self.assertEqual(a, select(self.x, self.base, 4, mode, 16)[0])
            self.assertEqual(len(set(a)), 16)
        with self.assertRaises(ValueError):
            select(self.x, self.base, 4, 'unknown', 16)

    def test_replay_and_confirmed_conflict(self):
        x = self.x[:32]
        y = np.array([0]*31+[1])
        ordinary = fit(self.base, x, y, False)
        conflict = fit(self.base, x, y, True)
        self.assertTrue(conflict['conflict'])
        self.assertTrue(conflict['expanded'])
        self.assertFalse(ordinary['expanded'])
        self.assertEqual(conflict, fit(self.base, x, y, True))
        self.assertEqual(predict(self.base, conflict, x).shape, (32,))
        self.assertFalse(fit(self.base, x[:-1], y[:-1], True)['conflict'])


if __name__ == '__main__':
    unittest.main()
