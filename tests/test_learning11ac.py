"""Private proposals must work with future tasks without seeing exam labels."""
import sys
import unittest
from pathlib import Path
try:
    import numpy as np
except ImportError:
    np = None
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
    from vibeweights.learning11ac import acquire, apply, ask, choose_block, extend, learn, proposals
    from trial_learning11ac import block, schedule


@unittest.skipIf(np is None, 'optional NumPy')
class LearningTests(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(42)
        self.x = self.rng.normal(size=(160, 10))
        self.p = self.rng.uniform(.01, .99, (160, 6))
        self.change = dict(kind='patch', column=7, low=-.2, high=.45, complement=False, source=1)

    def test_combine_previous_combination(self):
        p = extend(self.x, self.p, [self.change])
        feature = dict(self.change, kind='feature', weights=[1., -.5, -2., 1.])
        panel, options = proposals(self.x, p, [self.change, feature])
        control = proposals(self.x, p, [self.change, feature], self.rng)[0]
        self.assertEqual(panel.shape, control.shape)
        self.assertEqual(len(options), 12)
        self.assertTrue(any(v['source'] == 6 for v in options))
        for j, v in enumerate(options):
            np.testing.assert_allclose(panel[:, 7+j], apply(v, self.x, p))
        with self.assertRaises(ValueError):
            apply(dict(self.change, source=7), self.x, p)

    def test_exploration_and_replies(self):
        seen = []
        def answers(ids):
            seen.extend(ids)
            return [int(i % 2) for i in ids]
        _, ids, risk = ask(self.p[:64], np.zeros(6), answers)
        self.assertEqual(ids, seen)
        self.assertEqual(len(set(ids)), 12)
        for random in (False, True):
            study = acquire(self.p, risk, self.rng, random)
            self.assertEqual(len(set(study)), 96)
            self.assertTrue(set(study) <= set(range(160)))

    def test_new_predictors_train_without_a_world_id(self):
        y = (self.p[:96, 2] > .5) ^ (self.x[:96, 7] > .3)
        candidates = learn(self.x[:96], self.p[:96], y, [123])
        self.assertEqual({v['kind'] for v in candidates},
                         {'residual','short','long','expert','patch','feature'})
        for v in candidates:
            out = apply(v, self.x[96:], self.p[96:])
            self.assertTrue(np.all((0 <= out) & (out <= 1)))

    def test_allocation_and_coverage(self):
        for errors in (np.zeros(48), np.ones(48), self.rng.random(48)):
            for mode in ('fixed', 'active', 'random_examples'):
                spent = set()
                for j, err in enumerate(errors):
                    if choose_block(mode, j, j//6 not in spent, err):
                        self.assertNotIn(j//6, spent)
                        spent.add(j//6)
                self.assertEqual(len(spent), 8)
        course = list(schedule(12521))
        for i in range(0, 48, 12):
            self.assertEqual(sorted(v[0] for v in course[i:i+12]), list(range(12)))

    def test_reject_foreign_history(self):
        args = 12521, {}, {}, [], 'active'
        saved = block(*args, stop=0)
        with self.assertRaises(ValueError):
            block(*args, stop=0, saved=(saved[0]+' ', saved[1]))
        with self.assertRaises(ValueError):
            block(13521, *args[1:], stop=0, saved=saved)


if __name__ == '__main__':
    unittest.main()
