import copy
import importlib.util
import math
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('matched07', Path(__file__).resolve().parents[1] / 'scripts/trial_matched07.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class Matched07Test(unittest.TestCase):
    def test_total_movement_includes_all_groups(self):
        start = m.base.initial(1)
        end = copy.deepcopy(start)
        end['shared'][0][0] += 3
        end['heads']['omitted'][0] += 4
        self.assertAlmostEqual(m.total_movement(start, end), 5)

    def test_calibration_uses_no_development_or_final(self):
        original = m.base.examples
        def train_only(subject, split, count, seed):
            self.assertIn(split, ('train', 'pretrain'))
            return original(subject, split, count, seed)
        # One seed is sufficient to check isolation and selection, not inference.
        with patch.object(m.base, 'examples', side_effect=train_only):
            c = m.calibrate((20,))
        means = c['candidate_means']
        expected = min(m.CANDIDATES, key=lambda x: (abs(means[str(x)]-c['target_mean']), x))
        self.assertEqual(c['selected'], expected)
        self.assertEqual(len(means), 10)

    def test_prediction_changes_tally(self):
        before = [True, True, False, False]
        after = [False, True, True, False]
        lost = sum(a and not b for a,b in zip(before, after))
        gained = sum(not a and b for a,b in zip(before, after))
        self.assertEqual((lost, gained, sum(after)-sum(before)), (1, 1, gained-lost))
        self.assertEqual(m.describe([.1, .2, .3], True)['per_seed'], [.1, .2, .3])


if __name__ == '__main__':
    unittest.main()
