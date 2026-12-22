"""Synthetic numerical checks for the PT11R projection model."""
import json
import unittest

try:
    import numpy as np
    from vibeweights.neural11r import Model
except ImportError as exc:
    if exc.name != 'numpy':
        raise
    np = None


@unittest.skipIf(np is None, 'NumPy is not installed')
class ProjectionTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(42)
        self.x = rng.normal(size=(6, 7))
        self.y = np.array([[0, 0], [0, 0], [1, 0], [0, 1], [1, 1], [1, 1]], dtype=float)
        self.a = rng.normal(size=(6, 2))
        self.net = Model(4, width=4)

    def test_all_gradients(self):
        for strength, pair in ((0., 0.), (.6, .35)):
            _, grads = self.net._loss_and_grads(self.x, self.y, self.a, strength, pair)
            for key, value in self.net.params.items():
                for ix in np.ndindex(value.shape):
                    orig = value[ix]
                    value[ix] = orig + 1e-6
                    high = self.net._loss_and_grads(self.x, self.y, self.a, strength, pair)[0]
                    value[ix] = orig - 1e-6
                    low = self.net._loss_and_grads(self.x, self.y, self.a, strength, pair)[0]
                    value[ix] = orig
                    self.assertAlmostEqual(grads[key][ix], (high-low)/2e-6,
                                           delta=3e-8, msg=f'{key}{ix} {pair=}')

    def test_pair_means_match_only_both_labels(self):
        plain = self.net._loss_and_grads(self.x, self.y, self.a, pair=0)[0]
        with_pair = self.net._loss_and_grads(self.x, self.y, self.a, pair=.7)[0]
        z = self.net.project(self.x)
        expected = .7 * np.mean((z[[0, 4]] - z[[1, 5]])**2)
        self.assertAlmostEqual(with_pair - plain, expected)
        labels = self.y.copy()
        labels[1::2] = 1 - labels[::2]
        self.assertEqual(self.net._loss_and_grads(self.x, labels, self.a, pair=.7)[0],
                         self.net._loss_and_grads(self.x, labels, self.a, pair=0)[0])
        with self.assertRaises(ValueError):
            self.net.train(self.x[:3], self.y[:3], self.a[:3], pair=.1)
        self.net.train(self.x[:3], self.y[:3], self.a[:3], pair=0)

    def test_mask_bypass_and_frozen_projection(self):
        np.testing.assert_array_equal(self.net.project(self.x, bypass=True), self.x)
        direct = self.net.predict(self.x, bypass=True)
        plain = Model(4, learn=False, width=4)
        np.testing.assert_array_equal(direct, plain.predict(self.x))
        h1, h2 = self.net.hidden(self.x)
        self.assertEqual(h1.shape, (6, 4))
        self.assertEqual(h2.shape, (6, 4))
        self.assertEqual(self.net.auxiliary(self.x).shape, (6, 2))
        p = self.net.params
        expected = self.net._sigmoid(h2 @ p['wc'] + p['bc'])
        np.testing.assert_array_equal(expected, self.net.predict(self.x, mask=True))
        before = plain.params['projection'].copy()
        for _ in range(5):
            plain.train(self.x, self.y, self.a, pair=.1)
        np.testing.assert_array_equal(before, plain.params['projection'])
        np.testing.assert_array_equal(plain.project(self.x), self.x)

    def test_json_roundtrip_resume(self):
        self.net.train(self.x, self.y, self.a, strength=.3, pair=.2)
        restored = Model.restore(json.loads(json.dumps(self.net.state(), allow_nan=False)))
        np.testing.assert_array_equal(self.net.predict(self.x), restored.predict(self.x))
        self.assertEqual(self.net.train(self.x, self.y, self.a, strength=.3, pair=.2),
                         restored.train(self.x, self.y, self.a, strength=.3, pair=.2))
        self.assertEqual(self.net.state(), restored.state())
        state = self.net.state()
        state['params']['projection'][0][0] += 1
        self.assertNotEqual(state, self.net.state())

    def test_projection_receives_gradient(self):
        before = self.net.params['projection'].copy()
        self.net.train(self.x, self.y, self.a, pair=.2)
        self.assertGreater(np.max(np.abs(before - self.net.params['projection'])), .001)


if __name__ == '__main__':
    unittest.main()
