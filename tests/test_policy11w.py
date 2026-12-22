import sys
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'scripts')]


@unittest.skipIf(np is None, 'numpy unavailable')
class PolicyTests(unittest.TestCase):
    def test_evolution_and_budget(self):
        from vibeweights.policy11w import evolve, exercise
        from vibeweights.course11r import Model
        names = ('trial_cycle_recent', 'trial_cycle_hard', 'trial_late_recent', 'trial_late_hard')
        def evidence(values): return dict(zip(names, values))
        a = evolve(evidence((100, 10, 10, 10)))
        b = evolve(evidence((10, 10, 10, 100)))
        self.assertNotEqual(a, b)
        self.assertEqual(a[1], 'recent')
        self.assertEqual(b[1], 'hard')
        for policy in (a, b, 'cyclic'):
            self.assertEqual(policy[0].count('w'), 5) if isinstance(policy, tuple) else None
            net = Model(1)
            xy = np.zeros((32, 7)), np.zeros((32, 2))
            exercise(net, {'wake': xy}, [], policy)
            self.assertEqual(net.step, 10)

    def test_course_and_restart_with_withdrawal(self):
        from trial_policy11w import course, develop, evolve, restore, signature, snapshot
        from vibeweights.course11r import Model
        from vibeweights.policy11w import score
        blocks = course(2, (np.zeros(7), np.ones(7)))
        self.assertEqual(len(blocks), 40)
        x, y = blocks[0]['rare']
        self.assertTrue(np.all(y[::2, 0] != y[1::2, 0]))
        self.assertGreaterEqual(score(Model(1), blocks[0]['ordinary']), 0)
        parent = Model(4)
        full = develop(parent, blocks)
        first = develop(parent, blocks, stop=3)
        self.assertEqual(signature(full), signature(develop(parent, blocks, state=restore(snapshot(first)))))
        revised = develop(parent, blocks, omit=4, state=restore(snapshot(first)))
        fresh = develop(parent, blocks, omit=4)
        self.assertEqual(signature(revised), signature(fresh))
        self.assertEqual(evolve(revised[3]), evolve(fresh[3]))
        self.assertNotEqual(signature(full), signature(revised))


if __name__ == '__main__':
    unittest.main()
