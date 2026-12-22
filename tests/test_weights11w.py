"""Numerical, isolation and evidence checks on small unrelated inputs."""
import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.method11w import Network, fold, invariant, normalize, intervention, update
    from vibeweights.neural11r import Model
    from vibeweights.selection11w import order, select
    from vibeweights.sharing11w import pack, guard_routes, view


@unittest.skipIf(np is None, 'optional NumPy')
class TestWeights(unittest.TestCase):
    def test_fold_without_teacher(self):
        x = np.random.default_rng(42).normal(size=(20, 7))
        y = x + np.array([3, 0, 3, 0, 3, 0, 0])
        mat, _ = invariant(x, y)
        transform = normalize(x, mat)
        net = Network(7, 4, 3)
        student = fold(net, transform)
        np.testing.assert_allclose(student.predict(x), net.predict(x @ transform[0]+transform[1]))
        np.testing.assert_allclose(student.predict(x), student.predict(y))
        with self.assertRaises(ValueError):
            invariant(x, x)

    def test_unused_supervision_has_zero_influence(self):
        x = np.random.default_rng(43).normal(size=(20, 7))
        targets = np.zeros((20, 4))
        a, b = Network(7, 4, 2), Network(7, 4, 2)
        update(a, x, targets[:, :2], targets, 'binary')
        targets[:, 1:] = np.nan
        update(b, x, np.zeros((20, 2)), targets, 'binary')
        self.assertEqual(a.state(), b.state())
        (c, i), (d, j) = intervention(a, x, 42)
        self.assertNotEqual(i, j)
        for net in (c, d):
            self.assertEqual(sum(np.count_nonzero(v != a.params[k]) for k, v in net.params.items()), 1)

    def test_equal_models_share_and_are_detached(self):
        pool = [Model(5), Model(5), Model(5)]
        xy = np.zeros((4, 7)), np.ones((4, 2))
        records = [dict(cue=xy, ordinary=xy, rare=xy)]*2
        shared, info = pack(pool, records)
        self.assertEqual(info['copies'], [1]*5)
        self.assertIs(shared[0].params['w2'], shared[1].params['w2'])
        self.assertFalse(np.shares_memory(shared[1].params['w2'], pool[0].params['w2']))
        with self.assertRaises(ValueError):
            shared[2].params['w2'][0, 0] = 9.

    def test_routing_loss_restores_displaced_teacher(self):
        good, bad = Model(1), Model(2)
        for m in (good, bad):
            for value in m.params.values():
                value.fill(0.)
        good.params['bc'].fill(10.)
        bad.params['bc'].fill(-10.)
        xy = np.zeros((4, 7)), np.ones((4, 2))
        records = [dict(cue=xy, ordinary=xy, rare=xy)]
        packed = [view(bad), view(bad)]
        report = guard_routes([bad, good], records, packed, [[0]*5, [0]*5])
        self.assertEqual(report['initial_lost'], 6)
        self.assertEqual(report['final_lost'], 0)
        self.assertEqual(report['restored'], [1])

    def test_questions_ignore_exam_and_reject_duplicate_answers(self):
        p = np.array([[.4, .55], [.02, .94], [.5, .5]])
        self.assertEqual(order(p, [0, 1, 2], 'distance'), [1, 0, 2])
        self.assertEqual(select(p, [(1, 1)], 0)[0], 1)
        self.assertEqual(select(p, [], 0)[0], 0)
        with self.assertRaises(ValueError):
            select(p, [(1, 0), (1, 1)], 0)
