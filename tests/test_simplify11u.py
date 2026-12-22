import sys
import unittest
from unittest.mock import patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from vibeweights.simplify11u import Selector, changed, isolate
import tasks11r as r
import tasks11s as s
from tasks11u import panels


class SelectorTests(unittest.TestCase):
    def test_paid_learning_and_isolation(self):
        a, b = (4, 5, 6, 1, 2, 8, 9), (4, 7, 6, -1, 2, 10, 9)
        self.assertEqual(changed(a, b), [1, 3, 5])
        self.assertEqual(changed(a, isolate(a, b, 5)), [5])
        sel = Selector()
        sel.observe(5, (0, 1), (0, 1), (1, 1))
        self.assertEqual(sel.trials[5], 0)
        sel.observe(5, (0, 1), (1, 1), (1, 1))
        self.assertEqual(sel.choose([1, 3, 5]), 5)
        sel.observe(5, (0, 1), (1, 1), (0, 0))
        self.assertEqual((sel.trials[5], sel.successes[5]), (2, 1))
        with self.assertRaises(ValueError):
            isolate(a, b, 0)

    def test_heldout_and_shift(self):
        for world in ('floor', 'mirror', 'reverse'):
            out = panels('synthetic', world, {'steigt': 1, 'sinkt': -1}, n=8)
            self.assertEqual([tuple(p) for p in out['wording']], [tuple(p) for p in out['separate']])
            for i, pair in enumerate(out['separate']):
                (a, ya), (b, yb) = pair
                self.assertEqual(r.partition(a), 'boundary')
                self.assertEqual(r.partition(b), 'boundary')
                self.assertNotEqual(ya[0], yb[0])
                self.assertEqual(s.truth(a, 'classic'), s.truth(b, 'classic'))
                for name, shift in [('positive', 31), ('negative', -31)]:
                    for (x, y), (x2, y2) in zip(pair, out[name][i]):
                        self.assertEqual(x2, r._translated(x, shift))
                        self.assertEqual(y, y2)


class SyntheticTrialTests(unittest.TestCase):
    def test_equal_budgets_and_frozen_preparation(self):
        try:
            import numpy as np
        except ImportError:
            self.skipTest('numpy unavailable')
        import trial_simplify11u as trial
        from vibeweights.course11r import Model
        norm = (np.zeros(7), np.ones(7) * 25)
        models = [Model(12)]
        previous = trial.ROUNDS
        trial.ROUNDS = 4
        try:
            with patch.object(trial, 'truth', wraps=trial.truth) as teacher:
                results = [trial.study(123, 'reverse', arm, models, norm)[1] for arm in trial.ARMS]
                self.assertEqual(teacher.call_count, len(trial.ARMS) * 2 * trial.ROUNDS * 3)
            self.assertEqual(results[0], trial.study(123, 'reverse', 'learned', models, norm)[1])
        finally:
            trial.ROUNDS = previous
        for row in results:
            self.assertEqual(row['counts']['prepare_paid'], 12)
            self.assertEqual(row['counts']['target_paid'], 12)
        self.assertTrue(all(row['selector'] == results[0]['selector'] for row in results))


if __name__ == '__main__':
    unittest.main()
