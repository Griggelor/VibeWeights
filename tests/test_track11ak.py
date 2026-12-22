import sys
import unittest
from pathlib import Path
from unittest.mock import patch

try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
    import track11ak as ak


def data(boxes, features):
    return np.array(boxes, dtype=float).reshape(-1, 4), np.array(features, dtype=float).reshape(len(boxes), -1)


@unittest.skipIf(np is None, 'NumPy is not installed')
class Track11AKTests(unittest.TestCase):
    def test_later_observation_resolves_competing_paths_without_looking_at_plus15(self):
        anchor = np.array([0., 0., 10., 20.])
        ref = np.array([1., 0.])
        b, f = data([[0, 0, 10, 20], [10, 0, 10, 20]], [[.4867, .4907], [.9378, .5717]])
        c, g = data([[0, 0, 10, 20], [10, 0, 10, 20]], [[.4735, .2670], [.3316, .5207]])
        d, h = data([[10, 0, 10, 20]], [[.4389, .0216]])
        e, i = data([[10, 0, 10, 20]], [[.4389, .0216]])
        obs = [(5, b, f), (10, c, g), (15, d, h), (25, e, i)]
        single, _ = ak.beam_path(anchor, anchor, ref, obs, 1)
        multi, costs = ak.beam_path(anchor, anchor, ref, obs, 8)
        self.assertEqual(single[0][0], 0)
        self.assertEqual(multi[0][0], 10)
        self.assertGreater(costs['link_scores'], 0)
        obs[-1] = (25, *data([[0, 0, 10, 20]], [[1, 0]]))
        changed, _ = ak.beam_path(anchor, anchor, ref, obs, 8)
        self.assertTrue(np.array_equal(changed[0], multi[0]))
        self.assertTrue(np.array_equal(changed[1], multi[1]))

    def test_empty_proposals_abstain_and_costs_are_counted(self):
        box = np.array([0., 0., 10., 20.])
        empty = (np.empty((0, 4)), np.empty((0, 2)))
        full = data([[0, 0, 10, 20]], [[1, 0]])
        chosen, costs = ak.beam_path(box, box, np.array([1., 0.]),
                                     [(5, *empty), (10, *full), (15, *full), (25, *full)], 8)
        self.assertEqual(chosen, (None, None, None))
        self.assertEqual(costs['link_scores'], 0)

    def test_foreign_match_is_distinct_from_miss_and_proposal_coverage(self):
        truth = np.array([0., 0., 10., 20.])
        foreign = np.array([[30., 0., 10., 20.]])
        self.assertEqual(ak.aj.score(foreign[0], truth, foreign), 'other')
        self.assertLess(ak.aj.iou(foreign, truth).max(initial=0), .4)

    def test_event_denominator_and_paired_coverage(self):
        box = np.array([0., 0., 10., 20.])
        other = np.array([40., 0., 10., 20.])
        track = {t: (box, 1.) for t in range(1, 41)}
        track[11] = (box, 0.)
        track[12] = (box, 0.)
        by_time = {t: {1: box, 2: other} for t in track}
        def candidates(t):
            return data([box if t != 18 else other], [[1., 0.]])
        with patch.object(ak.aj, 'describe', return_value=np.array([1., 0.])), \
             patch.object(ak.aj, 'locate', return_value={'combined': other}):
            result = ak.evaluate({1: track}, by_time, candidates, lambda t: None)
        self.assertEqual(result['events'], 1)
        self.assertEqual(result['paired'], 1)
        self.assertEqual(result['coverage']['return']['available'], 1)
        self.assertEqual(result['coverage']['plus5']['missing'], 1)
        self.assertEqual(result['stats']['previous']['return']['other'], 1)
        self.assertEqual(result['return_given_proposal']['previous']['other'], 1)


if __name__ == '__main__':
    unittest.main()
