import sys
import unittest
from pathlib import Path
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
    from vibeweights.scope11y import features, transform, retract
    from tasks11r import partition


@unittest.skipIf(np is None, "optional NumPy")
class ScopeTests(unittest.TestCase):
    def test_feature_invariances_and_orbit_partition(self):
        x = np.array([[10, 8, 12, 1, 4, 17, 15], [20, 25, 16, -1, 2, 11, 13]], float)
        for law, magnitude in (('translation', 31), ('scale', 3)):
            y = transform(x, law, magnitude)
            np.testing.assert_allclose(features(x, ('translation', 'scale')), features(y, ('translation', 'scale')))
            self.assertEqual([partition(tuple(map(int, r))) for r in x], [partition(tuple(map(int, r))) for r in y])

    def test_simulator_counterexamples_and_supported_laws(self):
        from trial_scope11y import labels
        x = np.array([[10, 9, 10, 1, 2, 10, 14],
                      [10, 9, 10, 1, 2, 10, 13]], float)
        self.assertTrue(np.any(labels(x, 'anchor') != labels(transform(x, 'translation'), 'anchor')))
        self.assertTrue(np.any(labels(x, 'raised') != labels(transform(x, 'scale'), 'raised')))
        for world in ('floor', 'mirror'):
            for law in ('translation', 'scale'):
                np.testing.assert_array_equal(labels(x, world), labels(transform(x, law), world))

    def test_retraction_is_per_world_and_law(self):
        journal = [('floor', 'translation', (1, 1), (1, 1)),
                   ('floor', 'scale', (1, 1), (1, 1)),
                   ('anchor', 'translation', (1, 1), (0, 1)),
                   ('anchor', 'scale', (1, 1), (1, 1))]
        state = retract(journal)
        self.assertFalse(state['anchor', 'translation'])
        self.assertTrue(state['anchor', 'scale'])
        self.assertTrue(state['floor', 'translation'])
        self.assertTrue(retract(journal[1:])['floor', 'scale'])


if __name__ == '__main__':
    unittest.main()
