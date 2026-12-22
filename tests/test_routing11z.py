"""Mechanism checks requiring neither a teacher nor an archived learner."""
import json
import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.routing11z import Scorer, describe, drill, pick, first_questions, follow_up
    from vibeweights.discovery11z import designs, solve, choose


@unittest.skipIf(np is None, 'optional NumPy')
class RoutingTest(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(42)
        self.p = self.rng.random((64, 5))
        self.y = self.rng.integers(0, 2, 64)

    def test_candidate_exchange_and_growth(self):
        net = Scorer(5)
        v = describe(self.p[:, :3], self.y)
        np.testing.assert_array_equal(net.score(v), v[:, 0])
        before = net.state()
        for _ in range(10):
            net.teach(v, [.8, .2, .4])
        self.assertNotEqual(before, net.state())
        order = [3, 0, 4, 2, 1]
        a = net.score(describe(self.p[:, order], self.y))
        b = net.score(describe(self.p, self.y))
        np.testing.assert_allclose(a, b[order])
        self.assertEqual(len(b), 5)
        with self.assertRaises(ValueError):
            describe(self.p, -self.y)
        with self.assertRaises(ValueError):
            net.teach(v, [1., 0.])

    def test_checkpoint_roundtrip(self):
        net = Scorer(33)
        v = describe(self.p, self.y)
        target = self.rng.random(5)
        net.teach(v, target)
        snap = json.loads(json.dumps(net.state()))
        other = Scorer(31, snap)
        net.teach(v, target)
        other.teach(v, target)
        self.assertEqual(net.state(), other.state())
        snap[0][0][0] = float('nan')
        with self.assertRaises(ValueError):
            Scorer(31, snap)

    def test_tentative_choice_and_margin(self):
        ids = first_questions(self.p)
        c = describe(self.p[ids], self.y[ids])
        trial, follow = follow_up(self.p, ids, c[:, 0])
        self.assertEqual(trial, np.argmin(c[:, 0]))
        self.assertEqual(len(set(ids+follow)), 12)
        self.assertEqual(pick([.1, .09], 0), 0)
        self.assertEqual(pick([.1, .08], 0), 1)
        with self.assertRaises(ValueError):
            pick([.1, .08], 2)

    def test_operation_follows_cause(self):
        for loss, best, ops in ((.6, 0., ['route']*2), (.3, .3, ['apply']*2),
                                (.5, .2, ['route', 'apply'])):
            history = [dict(loss=loss, best=best, visits=0)]
            self.assertEqual([drill('diagnose', j, history, j)[0][1] for j in range(2)], ops)

    def test_no_future_practice(self):
        for mode in ('none', 'apply', 'route', 'joint', 'cyclic', 'late', 'diagnose'):
            history, jobs = [], []
            for j in range(80):
                history.append(dict(loss=.5, best=.25, visits=0))
                step = drill(mode, j, history, len(jobs))
                self.assertTrue(all(0 <= k <= j for k, op in step))
                if mode == 'late' and j < 60:
                    self.assertFalse(step)
                jobs += step
            self.assertEqual(len(jobs), 0 if mode == 'none' else 80)

    def test_blind_combination_selection(self):
        hidden = self.rng.choice([-1., 1.], size=(384, 8))
        extra = self.rng.normal(size=(384, 2))
        target = (hidden[:, 6]*extra[:, 0] > 0).astype(float)
        basis = designs(hidden, extra, True)
        self.assertEqual(choose(basis, target, 256), 6)
        order = self.rng.permutation(8)
        self.assertEqual(order[choose(basis[order], target, 256)], 6)
        whole = solve(basis, target)
        half = solve(basis, target, 4)
        np.testing.assert_array_equal(whole, solve(basis, target, 4, half))
        with self.assertRaises(ValueError):
            choose(basis, target, len(target))
