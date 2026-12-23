import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
try:
    import numpy as np
    import track11am as track
    import questions11am as questions
except ImportError:
    np = None


@unittest.skipIf(np is None, 'NumPy unavailable')
class ObservationTests(unittest.TestCase):
    def test_track_learns_cost_and_counts_foreign(self):
        rows = [dict(context=2, base='abstain', search='other', work=5, eligible=True),
                dict(context=3, base='abstain', search='hit', work=5, eligible=True)]
        policy = track.fit(rows)
        self.assertFalse(track.wants_search(policy, 2))
        self.assertTrue(track.wants_search(policy, 3))
        result = track.summarize(rows, policy)
        self.assertEqual(result['learned']['searches'], 1)
        self.assertEqual(result['search']['other'], 1)
        self.assertAlmostEqual(result['learned']['utility'], .995)

    def test_camera_policy_uses_calibration_gain(self):
        rows = [dict(context=0, truth=0, first=1, combined=0),
                dict(context=1, truth=0, first=0, combined=1)]
        policy = questions.fit(rows)
        self.assertTrue(questions.choose(policy, 0))
        self.assertFalse(questions.choose(policy, 1))
        self.assertFalse(questions.choose(questions.fit([dict(context=0, truth=0, first=0, combined=0)]), 0))

    def test_camera_lazy_reads(self):
        class Head:
            def scores(self, x): return x
        class Exp:
            head = Head()
        groups = {'train': [(0, 0, [0], [1])], 'cal': [(0, 1, [0], [1]), (0, 1, [0], [1])],
                  'test': [(0, 2, [0], [1])]}
        old = questions.episodes, questions.aj.Experiment, questions.score
        calls = []
        try:
            questions.episodes = lambda rows, pairs: groups
            questions.aj.Experiment = lambda train, n: Exp()
            def mock_score(exp, frames):
                calls.append(frames[0])
                return np.array([1., 0.])
            questions.score = mock_score
            result = questions.run(None, None, [0, 1])
            self.assertEqual(result['results']['learned']['camera5_reads'], 0)
            self.assertEqual(result['results']['both']['camera5_reads'], 1)
        finally:
            questions.episodes, questions.aj.Experiment, questions.score = old

if __name__ == '__main__': unittest.main()
