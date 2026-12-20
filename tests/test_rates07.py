import copy
import importlib.util
import math
from collections import Counter
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('rates07', Path(__file__).resolve().parents[1] / 'scripts/trial_rates07.py')
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


class Rates07Test(unittest.TestCase):
    def test_schedule_same_examples_and_balanced_orders(self):
        def contents(rows):
            return Counter((s, tuple(x), y) for s, (x, y) in rows)
        for epoch in range(2):
            reference = contents(r.schedule(0, 0, 'long', epoch))
            self.assertEqual(len(reference), 600)
            for order in range(3):
                for style in ('long', 'short', 'mixed'):
                    schedule = r.schedule(0, order, style, epoch)
                    self.assertEqual(contents(schedule), reference)
                    self.assertEqual(Counter(s for s, _ in schedule), {s: 200 for s in r.TAUGHT})
                    self.assertNotIn('omitted', {s for s, _ in schedule})

    def test_sgd_gradients_and_frozen_groups(self):
        model = r.initial(42)
        row = r.examples('old_a', 'train', 2, 42)[0]
        baseline = copy.deepcopy(model)
        def loss(m):
            _, p = r.forward(m, 'old_a', row[0])
            return -math.log(p if row[1] else 1-p)
        eps = 1e-5
        for group in ('shared', 'head'):
            plus, minus = copy.deepcopy(baseline), copy.deepcopy(baseline)
            def parameter(m):
                return m['shared'][0] if group == 'shared' else m['heads']['old_a']
            parameter(plus)[0] += eps
            parameter(minus)[0] -= eps
            numeric = (loss(plus)-loss(minus))/(2*eps)
            updated = copy.deepcopy(baseline)
            r.step(updated, 'old_a', row, 1, 1)
            actual = (parameter(baseline)[0]-parameter(updated)[0])/r.BASE_RATE
            self.assertAlmostEqual(numeric, actual, places=8)
        r.step(model, 'old_a', row, 0, 1)
        self.assertEqual(model['shared'], baseline['shared'])
        self.assertNotEqual(model['heads']['old_a'], baseline['heads']['old_a'])
        self.assertEqual(model['heads']['omitted'], baseline['heads']['omitted'])

    def test_trial_restarts_without_mutating_control(self):
        start = r.initial(7)
        original = copy.deepcopy(start)
        result = r.trial(start, 7, 0, 'short', (0., 1.))
        self.assertEqual(start, original)
        self.assertTrue(result['restart_equal'])
        self.assertTrue(result['omitted_head_equal'])
        self.assertEqual(result['movement']['shared'], 0.)
        self.assertGreater(result['movement']['heads']['new'], 0.)

    def test_data_are_balanced_disjoint_and_deterministic(self):
        train = r.examples('new', 'train', 200, 1)
        final = r.examples('new', 'final', 96, 1)
        self.assertEqual(Counter(y for _, y in train), {0: 100, 1: 100})
        self.assertEqual(train, r.examples('new', 'train', 200, 1))
        self.assertFalse({tuple(x) for x, _ in train} & {tuple(x) for x, _ in final})


if __name__ == '__main__':
    unittest.main()
