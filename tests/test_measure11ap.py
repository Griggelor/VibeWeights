import unittest
import json
try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest('optional NumPy')
from vibeweights.measure11ap import assess, scale


class MeasureTests(unittest.TestCase):
    def test_metrics_groups_and_strict_ties(self):
        y = np.zeros((4, 32))
        y[:, 0] = [0, 2, 0, 3]
        pred = y.copy()
        pred[1, 0] = 1  # Equidistant from both group 7 targets.
        result = assess(y, pred, np.zeros(32), [7, 7, 8, 8])
        assert result['hits'] == {'count': 3, 'total': 4}
        self.assertAlmostEqual(result['mse'], 1 / 128)
        self.assertAlmostEqual(result['null'], 13 / 128)
        self.assertAlmostEqual(result['skill'], 12 / 13)
        self.assertAlmostEqual(result['groups']['7']['mse'], 1 / 64)
        self.assertAlmostEqual(result['groups']['8']['null'], 9 / 64)
        json.dumps(result, allow_nan=False)


    def test_zero_null_and_singletons(self):
        y = np.zeros((2, 32))
        result = assess(y, y, np.zeros(32), [0, 1])
        assert result['skill'] is None
        assert result['hits'] == {'count': 2, 'total': 2}


    def test_scale_uses_development_rows_and_nonnegative_constraint(self):
        mean = np.full(32, .1)
        pred = np.tile(mean + .2, (2, 1))
        self.assertAlmostEqual(scale(np.tile(mean + .1, (2, 1)), pred, mean), .5)
        assert scale(np.tile(mean - .1, (2, 1)), pred, mean) == 0
        assert scale(pred, np.tile(mean, (2, 1)), mean) == 0


    def test_invalid_vectors(self):
        for bad in [np.zeros((0, 32)), np.zeros((2, 31)), np.full((2, 32), np.nan)]:
            with self.assertRaises(ValueError):
                assess(bad, bad, np.zeros(32), np.zeros(len(bad), dtype=int))


    def test_invalid_groups(self):
        y = np.zeros((2, 32))
        for groups in ([1], [1., 2.], [True, False]):
            with self.assertRaises(ValueError):
                assess(y, y, np.zeros(32), groups)
