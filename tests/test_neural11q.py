"""Synthetic checks for the PT11Q network; no external data is used."""
import json
import unittest

try:
    import numpy as np
    from vibeweights.neural11q import Network
except ImportError as exc:
    if exc.name != 'numpy':
        raise
    np = None


@unittest.skipIf(np is None, 'NumPy is not installed')
class NetworkTests(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(42)
        self.x = self.rng.normal(size=(5, 3))
        self.y = self.rng.integers(0, 2, size=(5, 2)).astype(float)
        self.a = self.rng.normal(size=(5, 2))
        self.net = Network(3, 2, 19, width=4)

    def test_all_analytical_gradients(self):
        # Includes both the classifier-to-bottleneck and auxiliary loss paths,
        # the learned gate, the direct classifier, and both hidden layers.
        for strength in (0.0, 0.7):
            _, grads = self.net._loss_and_grads(self.x, self.y, self.a, strength)
            for name, param in self.net.params.items():
                for index in np.ndindex(param.shape):
                    original = param[index]
                    eps = 1e-6
                    param[index] = original + eps
                    high = self.net._loss_and_grads(self.x, self.y, self.a, strength)[0]
                    param[index] = original - eps
                    low = self.net._loss_and_grads(self.x, self.y, self.a, strength)[0]
                    param[index] = original
                    self.assertAlmostEqual(grads[name][index], (high-low)/(2*eps),
                                           delta=2e-8, msg=f'{name}{index}, strength={strength}')

    def test_checkpoint_roundtrip_and_resume(self):
        self.net.train(self.x, self.y, self.a, strength=0.3)
        restored = Network.restore(json.loads(json.dumps(self.net.state(), allow_nan=False)))
        np.testing.assert_array_equal(self.net.predict(self.x), restored.predict(self.x))
        np.testing.assert_array_equal(self.net.auxiliary(self.x), restored.auxiliary(self.x))
        # Different batch size after restore, same Adam state and updates.
        for batch in (slice(0, 2), slice(None)):
            loss1 = self.net.train(self.x[batch], self.y[batch], self.a[batch], 0.3)
            loss2 = restored.train(self.x[batch], self.y[batch], self.a[batch], 0.3)
            self.assertEqual(loss1, loss2)
        self.assertEqual(self.net.state(), restored.state())
        snapshot = restored.state()
        snapshot['params']['b1'][0] += 5
        self.assertNotEqual(snapshot, restored.state())

    def test_mask_removes_only_bottleneck_and_preserves_state(self):
        state = self.net.state()
        masked = self.net.predict(self.x, mask=True)
        h2 = self.net._forward(self.x)[1]
        expected = self.net._sigmoid(h2 @ self.net.params['wc'] + self.net.params['bc'])
        np.testing.assert_array_equal(masked, expected)
        self.assertGreater(np.max(np.abs(masked - self.net.predict(self.x))), 1e-6)
        self.assertEqual(state, self.net.state())
        self.net.params['wb'][:] = 0
        np.testing.assert_array_equal(self.net.predict(self.x), self.net.predict(self.x, mask=True))

    def test_synthetic_training_and_zero_strength_control(self):
        x = self.rng.normal(size=(128, 3))
        aux = np.column_stack((x[:, 0] + x[:, 1], x[:, 2] - x[:, 1]))
        labels = (aux > 0).astype(float)
        net = Network(3, 2, 7, width=12)
        initial = net._loss_and_grads(x, labels, aux, 0.5)[0]
        for _ in range(250):
            net.train(x, labels, aux, 0.5)
        final = net._loss_and_grads(x, labels, aux, 0.5)[0]
        self.assertLess(final, initial * 0.18)
        self.assertGreater(np.mean((net.predict(x) > .5) == labels), .95)
        self.assertLess(np.mean((net.auxiliary(x) - aux) ** 2), .08)
        control1 = Network(3, 2, 7, width=4)
        control2 = Network(3, 2, 7, width=4)
        control1.train(self.x, self.y, self.a, strength=0)
        control2.train(self.x, self.y, self.a * 99, strength=0)
        self.assertEqual(control1.state(), control2.state())

    def test_validation(self):
        with self.assertRaises(ValueError):
            self.net.train(self.x[:0], self.y[:0], self.a[:0])
        with self.assertRaises(ValueError):
            self.net.train(self.x, self.y, self.a, strength=-1)
        with self.assertRaises(ValueError):
            self.net.predict(np.zeros((3, 4)))
        invalid = self.net.state()
        invalid['v']['b1'][0] = -1
        with self.assertRaises(ValueError):
            Network.restore(invalid)


if __name__ == '__main__':
    unittest.main()
