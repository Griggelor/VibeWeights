"""Small deterministic checks; no trial run or parent rebuilding."""
import json
import unittest
try:
    import numpy as np
except ImportError:
    np = None


@unittest.skipIf(np is None, 'NumPy unavailable')
class NovelTest(unittest.TestCase):
    def test_restart_and_withdrawal(self):
        from vibeweights.novel11z import fit, predict
        rng = np.random.default_rng(42)
        x = rng.normal(size=(80, 3)); y = (x[:, 0]*x[:, 1] > 0).astype(float)
        whole = fit(x, y, 4, True, 30)
        saved = json.loads(json.dumps(fit(x, y, 4, True, 15)))
        self.assertEqual(whole, fit(x, y, 4, True, 30, saved))
        revised = fit(x[40:], y[40:], 4, True, 30)
        self.assertNotEqual(whole, revised)
        self.assertEqual(revised, fit(x[40:].copy(), y[40:].copy(), 4, True, 30))
        self.assertEqual(predict(whole, x).shape, (80,))

    def test_scope_and_design(self):
        from vibeweights.novel11z import design, select_scope
        rng = np.random.default_rng(9)
        old, raw = rng.normal(size=(300, 2)), rng.normal(size=(300, 2))
        y = (raw[:, 0] > 0).astype(float)
        mask, model, _ = select_scope(old[:200], raw[:200], y[:200],
                                       (old[200:], raw[200:], y[200:]), 1, 150)
        self.assertIn(0, mask)
        self.assertEqual(design(old, raw, 'raw').shape, (300, 2))
        self.assertEqual(design(old, raw, 'bridge').shape, (300, 4))
        self.assertGreater(model['step'], 0)


if __name__ == '__main__':
    unittest.main()
