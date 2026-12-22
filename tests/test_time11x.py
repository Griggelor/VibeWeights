import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'scripts')]

from vibeweights.time11x import ARMS, BLOCKS, BUDGET, allocation


class AllocationTests(unittest.TestCase):
    def test_exact_budget_and_prior_evidence(self):
        for mode in ARMS:
            remaining = BUDGET
            allocations = []
            for i in range(BLOCKS):
                n = allocation(mode, i, remaining, [.5]*i, 17)
                self.assertGreaterEqual(n, 0)
                self.assertLessEqual(n, min(4, remaining))
                allocations.append(n)
                remaining -= n
            self.assertEqual(remaining, 0)
            self.assertEqual(sum(allocations), BUDGET)
        self.assertGreater(allocation('adaptive', 3, 60, [.7], 1),
                           allocation('adaptive', 3, 60, [.0], 1))

    def test_neural_replay(self):
        try:
            import numpy as np
            from vibeweights.course11r import Model
            from trial_time11x import run_arm
        except ImportError as exc:
            if exc.name == 'numpy':
                self.skipTest('numpy unavailable')
            raise
        rng = np.random.default_rng(42)
        x = rng.normal(size=(16, 7))
        y = np.column_stack((x[:, 0] > 0, x[:, 1] > 0)).astype(float)
        data = [((x + i*.001, y), (x, y)) for i in range(BLOCKS)]
        exams = {w: {'recall': (x, y), 'transfer': (x, y)}
                 for w in ('classic', 'plus', 'floor', 'bounce')}
        net = Model(4, width=8)
        original = run_arm(4, net, data, exams, 'adaptive')
        snapshot = run_arm(4, net, data, exams, 'adaptive', stop=32)
        self.assertEqual(original, run_arm(4, net, data, exams, 'adaptive', checkpoint=snapshot))
        removed = run_arm(4, net, data, exams, 'adaptive', omit=40)
        self.assertEqual(removed, run_arm(4, net, data, exams, 'adaptive', checkpoint=snapshot, omit=40))
        self.assertNotEqual(original['state'], removed['state'])
        self.assertNotEqual(original['state'], net.state())


if __name__ == '__main__':
    unittest.main()
