import sys
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
if np is not None:
    import object11am as obj


@unittest.skipIf(np is None, 'NumPy unavailable')
class ObjectTests(unittest.TestCase):
    def make(self, job, shift=0):
        n = 50
        pose = np.zeros((n, 3))
        pose[:, 0] = np.arange(n) * .005 + shift
        confidence = np.ones(n)
        mapping = np.repeat(np.arange(n), 100)
        joints = np.zeros((len(mapping), 9))
        force = np.zeros((len(mapping), 3))
        force[2200:, :2] = .2
        torque = np.zeros((len(mapping), 9))
        return obj.prepare(job, 'rig', np.array([.15, 0, 0]), pose, confidence,
                           np.arange(n) * .1, mapping, joints, force, torque)

    def test_dense_and_causal(self):
        row = self.make(1)
        self.assertGreater(len(row['y']), 30)
        self.assertTrue(np.all(row['y'][:, 4] == 1))
        self.assertTrue(np.allclose(row['threshold'], .05))
        self.assertTrue(np.allclose(row['velocity'] - row['before'], row['y'][:, :3]))

    def test_selection_and_groups(self):
        result = obj.measure([self.make(i, i * .001) for i in range(3)])
        self.assertIn(result['chosen'], obj.CANDIDATES)
        self.assertEqual(result['gate'], 'open')
        self.assertEqual(result['results']['state']['still']['n'], 0)
        self.assertEqual(result['results']['state']['all']['n'], len(self.make(2)['y']))

    def test_invalid_rig(self):
        rows = [self.make(i) for i in range(3)]
        rows[-1]['robot'] = 'other'
        with self.assertRaises(ValueError):
            obj.measure(rows)


if __name__ == '__main__':
    unittest.main()
