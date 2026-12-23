import tempfile
import unittest
from pathlib import Path

try:
    import numpy as np
    from vibeweights.switch11ar import Selector, simple
except ImportError:
    np = None


@unittest.skipIf(np is None, 'numpy is required')
class SelectorTests(unittest.TestCase):
    def setUp(self):
        self.x = np.linspace(-1, 1, 100)[:, None]
        # Ground truth is zero; errors vary linearly with visible motion.
        self.y = np.zeros((100, 32))
        self.g = np.empty((100, 2, 32))
        self.g[:, 0, :] = np.sqrt(1 + .8 * self.x)
        self.g[:, 1, :] = np.sqrt(1 - .8 * self.x)

    def test_selectivity_and_cost(self):
        model = Selector([0, 0]).fit(self.x, self.g, self.y)
        self.assertTrue(np.all(model.choose(self.x[:40], self.g[:40]) == 0))
        self.assertTrue(np.all(model.choose(self.x[-40:], self.g[-40:]) == 1))
        self.assertEqual(model.estimate(self.x, self.g).shape, (100, 2))
        costly = Selector([0, 10]).fit(self.x, self.g, self.y)
        self.assertTrue(np.all(costly.choose(self.x, self.g) == 0))
        np.testing.assert_allclose(model.estimate(self.x, self.g), costly.estimate(self.x, self.g))

    def test_simple_motion_split(self):
        choices = simple(self.x, self.g, self.y, [0, 0], np.array([[-.8], [.8]]))
        np.testing.assert_array_equal(choices, [0, 1])
        np.testing.assert_array_equal(simple(self.x, self.g, self.y, [0, 10], self.x), 0)

    def test_roundtrip_and_no_inference_outcomes(self):
        model = Selector([.1, .2]).fit(self.x, self.g, self.y)
        before = model.estimate(self.x, self.g)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'selector'
            model.save(path)
            restored = Selector.load(path)
            np.testing.assert_array_equal(restored.estimate(self.x, self.g), before)
            np.testing.assert_array_equal(restored.choose(self.x, self.g), model.choose(self.x, self.g))
        # Training inputs may be mutated after fitting without changing inference.
        self.y[:] = 99
        np.testing.assert_array_equal(model.estimate(self.x, self.g), before)

    def test_validation(self):
        with self.assertRaises(ValueError): Selector([-1, 0])
        with self.assertRaises(ValueError): Selector([0, 0]).choose(self.x, self.g)
        with self.assertRaises(ValueError): Selector([0, 0]).fit(self.x, self.g, self.y[:, :1])
        model = Selector([0, 0]).fit(self.x, self.g, self.y)
        with self.assertRaises(ValueError): model.choose(self.x, self.g[:, :1])
        with self.assertRaises(ValueError): model.choose(np.full_like(self.x, np.nan), self.g)
        self.assertEqual(model.choose(self.x[:0], self.g[:0]).shape, (0,))


if __name__ == '__main__':
    unittest.main()
