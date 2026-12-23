import sys
import unittest
from pathlib import Path
from unittest.mock import patch
try:
    import numpy as np
except ImportError:
    np = None

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
if np is not None:
    import track11al as al


@unittest.skipIf(np is None, "optional numpy")
class Track11ALTests(unittest.TestCase):
    def test_regions_respect_frame_and_no_truth(self):
        box = np.array([30., 30., 10., 20.])
        boxes = al.regions(box, box, 10, (100, 100, 3))
        self.assertEqual(len(boxes), 75)
        self.assertTrue(np.all(boxes[:, :2] >= 0))
        self.assertTrue(np.all(boxes[:, :2] + boxes[:, 2:] <= 100))

    def test_region_abstains_when_scores_low(self):
        box = np.array([30., 30., 10., 20.])
        result, count = al.choose_region(box, box, np.array([1., 0.]), 10,
                                         np.zeros((100, 100, 3)),
                                         lambda frame, b: np.zeros(2))
        self.assertIsNone(result)
        self.assertEqual(count, 75)

    def test_baseline_preserved_search_only_on_abstention(self):
        box = np.array([30., 30., 10., 20.])
        other = np.array([60., 30., 10., 20.])
        track = {t: (box, 1.) for t in range(1, 41)}
        track[11] = (box, 0.)
        track[12] = (box, 0.)
        by_time = {t: {1: box, 2: other} for t in track}
        def candidates(t):
            return np.array([box]), np.array([[1., 0.]])
        def locate(anchor, prior, ref, elapsed, boxes, features):
            return {'combined': None if elapsed == 3 else boxes[0]}
        with patch.object(al.aj, 'describe', return_value=np.array([1., 0.])), \
             patch.object(al.aj, 'locate', side_effect=locate), \
             patch.object(al, 'choose_region', return_value=(other, 2)) as search:
            result = al.evaluate({1: track}, by_time, candidates, lambda t: np.zeros((100, 100, 3)))
        self.assertEqual(search.call_count, 1)
        self.assertEqual(result['stats']['previous']['return']['abstain'], 1)
        self.assertEqual(result['stats']['region']['return']['other'], 1)
        self.assertEqual(result['stats']['region']['plus5']['hit'], 1)
        self.assertEqual(result['delay_frames']['return'], 5)

    def test_later_frame_does_not_change_return_or_plus5(self):
        box = np.array([30., 30., 10., 20.])
        other = np.array([60., 30., 10., 20.])
        track = {t: (box, 1.) for t in range(1, 41)}
        track[11] = (box, 0.)
        track[12] = (box, 0.)
        by_time = {t: {1: box, 2: other} for t in track}
        def run(last):
            def candidates(t):
                b = last if t == 28 else box
                return np.array([b]), np.array([[1., 0.]])
            with patch.object(al.aj, 'describe', return_value=np.array([1., 0.])):
                return al.evaluate({1: track}, by_time, candidates, lambda t: np.zeros((100, 100, 3)))
        a, b = run(box), run(other)
        for method in al.METHODS:
            for tag in ('return', 'plus5'):
                self.assertEqual(a['stats'][method][tag], b['stats'][method][tag])


if __name__ == '__main__':
    unittest.main()
