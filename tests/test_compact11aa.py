import unittest
from unittest.mock import patch
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.compact11aa import compact


@unittest.skipIf(np is None, 'optional NumPy')
class Model:
    def __init__(self, value):
        self.params = {'w': np.array([value], dtype=float)}
        self.m, self.v = {}, {}

    def predict(self, x):
        return np.full((len(x), 1), self.params['w'][0])


@unittest.skipIf(np is None, 'optional NumPy')
class CompactTests(unittest.TestCase):
    def test_loss_on_other_lesson_restores_individual_expert(self):
        pool = [Model(0.9), Model(0.1)]
        candidate = [Model(0.9), Model(0.9)]
        x = np.zeros((2, 1))
        records = [dict(ordinary=(x, np.zeros((2, 1))), rare=(x, np.zeros((2, 1))))]
        with patch('vibeweights.compact11aa.pack', return_value=(candidate, {'index_bytes': 8})):
            packed, info = compact(pool, records)
        self.assertEqual(info['restored'], [1])
        self.assertGreater(info['visible_lost'][1], 0)
        self.assertEqual(packed[1].params['w'][0], 0.1)
        self.assertFalse(np.shares_memory(packed[1].params['w'], pool[1].params['w']))
        self.assertEqual(info['parameter_bytes'], 16)

    def test_archive_alias_is_rejected(self):
        pool = [Model(0.9)]
        with patch('vibeweights.compact11aa.pack', return_value=(pool[:], {'index_bytes': 0})):
            with self.assertRaisesRegex(ValueError, 'alias'):
                compact(pool, [])


if __name__ == '__main__':
    unittest.main()
