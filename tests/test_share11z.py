"""Visible-only routing and pair-level attribution checks."""
import unittest

try:
    import numpy as np
    from vibeweights.share11z import pair_success, route, router_bytes, train_router
    from vibeweights.dream11y import attribution
except ImportError:
    np = None


@unittest.skipIf(np is None, 'NumPy unavailable')
class SharingRepairTests(unittest.TestCase):
    class Model:
        def __init__(self, value):
            self.value = value
        def predict(self, x):
            return np.full((len(x), 2), self.value)

    def test_training_uses_guards_and_keeps_private_state(self):
        models = [self.Model(0.), self.Model(1.)]
        x = np.array([[0.], [1.]])
        records = [dict(cue=(x, np.zeros((2, 2))), rare=(x, np.zeros((2, 2)))),
                   dict(cue=(x, np.ones((2, 2))), rare=(x, np.ones((2, 2))))]
        router = train_router(models, records)
        self.assertEqual(router['examples'], 4)
        self.assertEqual(route(router, records[0]['cue']), 0)
        self.assertEqual(route(router, records[1]['cue']), 1)
        self.assertGreater(router_bytes(router), 0)
        records[0]['cue'][1][:] = 1
        self.assertEqual(route(router, (x, np.zeros((2, 2)))), 0)

    def test_pair_attribution_and_incomplete_guard(self):
        x = np.zeros((4, 1))
        y = np.zeros((4, 2))
        old, new = self.Model(0.), self.Model(1.)
        result = attribution([old, new], [new, old], 0, 1, x, y)
        self.assertEqual(result['weights']['lost'], 2)
        self.assertEqual(result['routing']['gained'], 2)
        with self.assertRaises(ValueError):
            pair_success(old, x[:3], y[:3])


if __name__ == '__main__':
    unittest.main()
