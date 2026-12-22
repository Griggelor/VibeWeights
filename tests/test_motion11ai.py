import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
try:
    import numpy as np
except ImportError:
    np = None
else:
    import breakfast11ai as food
    import track11ai as track


@unittest.skipIf(np is None, 'optional NumPy')
class MotionTests(unittest.TestCase):
    def test_teacher_cuts(self):
        spans = [(1, 23, 'a'), (24, 42, 'b'), (43, 62, 'c'), (63, 90, 'd')]
        self.assertEqual(list(food.windows(spans)), [(23, ('a',), ('b','c'))])
        f = np.random.default_rng(8).integers(0, 256, (20,48,64))
        other = f.copy()
        other[:-2] = 0
        for mode in ('still','linear'):
            np.testing.assert_array_equal(food.measure(f, mode), food.measure(other, mode))
        self.assertFalse(np.array_equal(food.measure(f, 'movie'), food.measure(f,'reverse')))

    def test_ambiguity_from_training_only(self):
        f = np.random.default_rng(72).integers(0, 256, (20,48,64))
        rows = [(person, ('start',), f, (name,'dish',(name,'serve')))
                for person,name in [(3,'x'),(4,'y'),(42,'x'),(43,'z')]]
        r = food.evaluate(rows)
        self.assertEqual(r['openers'], ['start'])
        self.assertEqual(r['test'], 2)
        self.assertLessEqual(r['modes']['movie']['hits'][0], 1)
        with self.assertRaises(ValueError):
            food.evaluate(rows[1:])

    def test_identity_types(self):
        mask = np.array([[1,2],[0,255]])
        for point, expected in [([0,0],'correct'),([1,0],'other'),([0,1],'background'),
                                ([1,1],'void'),([-1,1],'outside'),(None,'abstain')]:
            self.assertEqual(track.guess(mask,1,point), expected)
        pts = np.array([[0,1],[1,1],[9,9]])
        np.testing.assert_array_equal(track.central(pts), [1,1])
        self.assertIsNone(track.central([]))
