"""Contracts for PT11S branching, label boundaries and trusted reconstruction."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
try:
    import numpy as np
    from trial_path11s import load, save, study
    from trial_separation11s import contrast, partition, truth
    from trial_questions11s import confirm, designed, eligible, select
    from vibeweights.course11r import Model
    from vibeweights.development11s import candidate, choices, decide, intervals
    from vibeweights.invent11s import Selector
except ImportError as exc:
    if exc.name != 'numpy':
        raise
    np = None


@unittest.skipIf(np is None, 'NumPy unavailable')
class DevelopmentTests(unittest.TestCase):
    def setUp(self):
        self.models = [Model(j) for j in range(5)]
        self.net = self.models[-1]
        self.norm = np.zeros(7), np.ones(7)*12.

    def test_isolated_paths_and_feedback(self):
        rng = np.random.default_rng(42)
        xy = rng.normal(size=(32, 7)), rng.integers(0, 2, size=(32, 2))
        old = tuple(v[:8] for v in xy)
        initial = [m.state() for m in self.models]
        proposals = {a: candidate(self.net, self.models, a, xy, old, 4)[0]
                     for a in choices('adaptive', 0, set())}
        self.assertEqual(proposals['grow'].width, 36)
        self.assertEqual(proposals['keep'].step, 0)
        self.assertEqual(proposals['replay'].step, 2)
        self.assertEqual(initial, [m.state() for m in self.models])
        for a in proposals:
            target = proposals[a].predict(xy[0])
            # A return to the same initial weights can tie the continuation.
            pick = decide(proposals, (xy[0], target))
            np.testing.assert_array_equal(proposals[pick].predict(xy[0]), target)

    def test_exam_data_cannot_be_confirmed(self):
        x = next((v, 3, 5, 1, 3, 14, 8) for v in range(3, 26)
                 if not eligible((v, 3, 5, 1, 3, 14, 8)))
        with self.assertRaises(ValueError):
            confirm([(x, x)], 'floor')

    def test_proposals_are_blind_to_world_and_external_is_separate(self):
        def choose(w):
            return select('a', w, [], self.net, self.models, self.norm, Selector('gain'))[0]
        self.assertEqual(choose('floor'), choose('reverse'))
        for w in ('floor', 'cap', 'bounce', 'reverse'):
            pool, _ = designed(73, w, [])
            self.assertEqual(len(pool), 64)
            for pair in pool:
                results = confirm([pair], w)
                self.assertNotEqual(results[0][1][0], results[1][1][0])

    def test_foreign_context_and_modified_blob(self):
        record = save(['line', 1], self.net, [], Selector('gain'), [])
        with self.assertRaises(ValueError):
            load(record, ['other', 1])
        with self.assertRaises(ValueError):
            load((record[0]+' ', record[1]), ['line', 1])

    def test_floor_separates_both_prior_rules(self):
        for split in ('train', 'boundary'):
            pairs = contrast(32, split, 32)
            self.assertEqual(len({x for p in pairs for x in p}), 64)
            for pair in pairs:
                self.assertEqual({partition(x) for x in pair}, {split})
                self.assertEqual({truth(x, 'classic') for x in pair}, {(0, 1)})
                self.assertEqual({truth(x, 'bounce') for x in pair}, {(1, 1)})
                self.assertEqual({truth(x, 'floor') for x in pair}, {(0, 1), (1, 1)})
                self.assertEqual([i for i in range(7) if pair[0][i] != pair[1][i]], [5])

    def test_early_withdrawal(self):
        args = 3501, self.models, self.norm, 'test', 'adaptive'
        first = study(*args, stop=1)[2]
        revised = study(*args, stop=3, start=first, omit=True)
        self.assertEqual(revised[2], study(*args, stop=3, omit=True)[2])
        self.assertEqual(revised[1][1]['paid'], 30)
        with self.assertRaises(ValueError):
            study(*args, stop=4, start=revised[2], omit=True)
        for n in range(13):
            self.assertEqual(len(intervals(n, 12)), n)


if __name__ == '__main__':
    unittest.main()
