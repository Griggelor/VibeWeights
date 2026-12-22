"""Private growth, readout collisions, rehearsal and safe restoration."""
from copy import deepcopy
import unittest

try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.neural11q import Network
    from vibeweights.features11y import Library, collisions
    from vibeweights.course11y import Student, allocation


@unittest.skipIf(np is None, 'optional NumPy')
class CourseTests(unittest.TestCase):
    def setUp(self):
        self.base = Network(7, 1, 21, width=8)
        self.x = np.random.default_rng(42).normal(size=(128, 7))
        self.y = (self.x[:, :2] >= 0).astype(float)

    def test_find_hidden_collisions_without_labels(self):
        x = self.x[:12]
        h = np.repeat(x[:6], 2, axis=0)
        ids = collisions(h, x, 5)
        self.assertEqual(len(set(ids)), 10)
        np.testing.assert_array_equal(h[ids[::2]], h[ids[1::2]])
        with self.assertRaises(ValueError):
            collisions(h, x, 7)

    def test_readout_alone_or_escalation(self):
        lib = Library(self.base)
        y = np.ones_like(self.y)
        first = lib.proposals(self.x, y, 34, 'ladder', False)
        self.assertEqual([p['kind'] for p in first], ['output'])
        full = lib.proposals(self.x, y, 34, 'ladder', True)
        self.assertEqual([p['kind'] for p in full], ['output', 'combine', 'bridge', 'private', 'expert'])
        np.testing.assert_array_equal(first[0]['weight'], full[0]['weight'])

    def test_immutable_paths_and_rehearsal(self):
        net = Student(self.base)
        original = self.base.state()
        for kind in ('output', 'combine', 'bridge', 'private', 'expert'):
            opts = net.lib.proposals(self.x, self.y, 37, 'all', True)
            best = next(i for i, p in enumerate(opts) if p['kind'] == kind)
            before = net.predict(self.x)
            votes = net.offer(self.x, opts)
            wanted = votes[:, before.shape[1]+best]
            forced = np.ones_like(votes)
            forced[:, before.shape[1]+best] = 0
            idx, chosen = net.select(forced, np.zeros(len(self.x)), opts)
            self.assertEqual(chosen, kind)
            np.testing.assert_allclose(net.predict(self.x)[:, idx], wanted, atol=1e-9)
            frozen = net.lib.state()
            net.rehearse(self.x, self.y[:, 0], idx)
            self.assertEqual(frozen, net.lib.state())
            np.testing.assert_allclose(net.predict(self.x)[:, :idx], before, atol=1e-12)
            np.testing.assert_array_equal(Student(self.base, net.state()).predict(self.x), net.predict(self.x))
        self.assertEqual(original, self.base.state())
        bad = deepcopy(net.state())
        bad[0][1]['pair'] = [0, 3]
        with self.assertRaises(ValueError):
            Student(self.base, bad)
        bad = deepcopy(net.state())
        bad[1][0][0] = float('nan')
        with self.assertRaises(ValueError):
            Student(self.base, bad)

    def test_drill_budget(self):
        for mode in ('early', 'cyclic', 'late', 'adaptive'):
            budget = 48
            trace = []
            for j in range(48):
                n = allocation(mode, j, budget, [i%3/4 for i in range(j)])
                self.assertIn(n, range(5))
                budget -= n
                trace.append(n)
            self.assertEqual(budget, 0)
            if mode == 'cyclic':
                self.assertEqual(trace, [0, 0, 0, 4]*12)
            if mode == 'early':
                self.assertEqual(trace[:12], [4]*12)
            if mode == 'late':
                self.assertEqual(trace[-12:], [4]*12)

    def test_expanding_choice_keeps_prior_stands(self):
        net = Student(self.base)
        options = net.lib.proposals(self.x, self.y, 3, 'all', True)
        before = net.state()
        index, kind = net.select(np.full((128, 7), .5), self.y[:, 0], options)
        self.assertEqual((index, kind), (0, 'reuse'))
        self.assertEqual(before, net.state())

    def test_course_rejects_stale_checkpoints(self):
        import sys
        from pathlib import Path
        from unittest.mock import patch
        with patch.object(sys, 'path', [str(Path(__file__).resolve().parents[1]/'scripts'), *sys.path]):
            from trial_course11y import course
        args = 12, self.base, [], 'identity', 'adaptive'
        body, seal = course(*args, stop=0)
        with self.assertRaises(ValueError):
            course(*args, checkpoint=(body, 'wrong'))
        with self.assertRaises(ValueError):
            course(*args, checkpoint=(body, seal), intervention='mute')
        with self.assertRaises(ValueError):
            course(*args, checkpoint=(body, seal), plan=[0]*48)
