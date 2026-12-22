import json
import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.exceptions11aa import choose, confirm, mask, predict, propose


@unittest.skipIf(np is None, 'optional NumPy')
class ExceptionsTest(unittest.TestCase):
    def test_learns_from_examples_and_confirms_independently(self):
        x = np.arange(20, dtype=float).reshape(-1, 1)
        baseline = np.zeros(20, int)
        y = (x[:, 0] >= 15).astype(int)
        rule = propose(x, baseline, y)
        self.assertEqual(rule['threshold'], 14.5)
        self.assertIsNotNone(confirm(rule, x, baseline, y))
        self.assertIsNone(confirm(rule, x, baseline, baseline))
        self.assertTrue(np.array_equal(predict(json.loads(json.dumps(rule)), x, baseline), y))

    def test_no_contradiction_or_false_confirmation(self):
        x = np.arange(12).reshape(-1, 1)
        b = np.zeros(12, int)
        self.assertIsNone(propose(x, b, b))
        self.assertTrue(np.array_equal(predict(None, x, b), b))
        self.assertIsNone(confirm(None, x, b, b))

    def test_boundary_selection_uses_both_sides_without_labels(self):
        x = np.arange(20).reshape(-1, 1)
        rule = dict(column=0, threshold=9.5, direction=1)
        ids = choose(x, rule, np.random.default_rng(42), 8)
        self.assertEqual(len(set(ids)), 8)
        self.assertEqual(int(mask(rule, x[ids]).sum()), 4)
        self.assertEqual(set(ids), set(range(6, 14)))

    def test_changed_distractor_exposes_correlation_dependence(self):
        x = np.column_stack((np.arange(20), np.arange(20) >= 15))
        b = np.zeros(20, int)
        y = (x[:, 0] >= 15).astype(int)
        rule = confirm(propose(x, b, y), x, b, y)
        self.assertEqual(rule['column'], 1)
        altered = x.copy(); altered[:, 1] = 1-altered[:, 1]
        self.assertTrue(np.array_equal(predict(rule, x, b), y))
        self.assertFalse(np.array_equal(predict(rule, altered, b), y))

    def test_rejects_bad_observations(self):
        with self.assertRaises(ValueError):
            propose([[1]], [0], [2])


if __name__ == '__main__':
    unittest.main()
