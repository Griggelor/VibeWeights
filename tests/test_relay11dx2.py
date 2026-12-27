from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import relay11dx2 as relay


class Relay(unittest.TestCase):
    def test_self_relay_and_distinct_teacher(self):
        rng = np.random.default_rng(140)
        x = rng.normal(size=(8, 3, 5))
        z = rng.normal(size=(8, 3, 9))
        y = rng.normal(size=(3, 3, 3))
        base = relay.dx.ridge(x[:3], y)
        np.testing.assert_allclose(relay.project(x, x, y), base, atol=1e-14)
        self.assertGreater(np.linalg.norm(relay.project(x, z, y)-base), .01)
        with self.assertRaises(ValueError):
            relay.project(x[:3], z[:3], y)

    def test_unused_labels_do_not_affect_students(self):
        data = relay.du.material()
        rng = np.random.default_rng(112)
        x, z = [rng.normal(size=(48, 3, 16)) for _ in range(2)]
        heads, indices = relay.students(data, x, z, 17)
        self.assertEqual(len(set(indices)), 18)
        bad = [(f, a, b) if i in indices else (f, None, None)
               for i, (f, a, b) in enumerate(data)]
        self.assertEqual((heads, indices), relay.students(bad, x, z, 17))
        self.assertNotEqual(heads['local_r2'], heads['local'])
        self.assertEqual(heads['local_input'], relay.students(data, -x, z, 17)[0]['local_input'])
