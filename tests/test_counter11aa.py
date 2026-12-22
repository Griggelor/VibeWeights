import json
import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.counter11aa import fit, confirm, mask, predict


@unittest.skipIf(np is None, 'optional NumPy')
class CounterTest(unittest.TestCase):
    def test_two_conditions_improve_training_and_generalize(self):
        x = np.array([[a, b] for a in range(8) for b in range(8)], float)
        baseline = np.zeros(len(x), int)
        y = ((x[:, 0] >= 5) & (x[:, 1] >= 4)).astype(int)
        one = fit(x, baseline, y, False)
        two = fit(x, baseline, y, True)
        self.assertEqual(len(two['terms']), 2)
        self.assertGreater(two['train_gain'], 0 if one is None else one['train_gain'])
        self.assertTrue(np.array_equal(predict(two, x, baseline), y))
        self.assertTrue(np.array_equal(mask(two, x), mask(json.loads(json.dumps(two)), x)))

    def test_independent_confirmation_can_reject_spurious_feature(self):
        x = np.column_stack((np.arange(20), np.arange(20) >= 15))
        b = np.zeros(20, int); y = (x[:, 0] >= 15).astype(int)
        candidate = fit(x, b, y, False)
        self.assertEqual(candidate['terms'][0]['column'], 1)
        self.assertIsNotNone(confirm(candidate, x, b, y))
        intervention = x.copy(); intervention[:, 1] = 1-intervention[:, 1]
        self.assertIsNone(confirm(candidate, intervention, b, y))

    def test_no_errors_and_invalid_inputs(self):
        x = np.arange(20).reshape(-1, 1); b = np.zeros(20, int)
        self.assertIsNone(fit(x, b, b, True))
        self.assertTrue(np.array_equal(predict(None, x, b), b))
        with self.assertRaises(ValueError):
            fit(x, b, np.full(20, 2), True)


if __name__ == '__main__':
    unittest.main()
