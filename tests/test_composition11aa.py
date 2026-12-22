import json
import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.context11aa import Memory, challenge
    from vibeweights.composition11aa import expand, shortlist, proposals, evaluate, forward
    from vibeweights.factors11aa import start, fit, choose


@unittest.skipIf(np is None, 'optional NumPy')
class CompositionTest(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(42)
        self.s = rng.choice([-1., 1.], (192, 16))
        self.x = rng.normal(size=(192, 9))
        self.y = (self.s[:, 3] == self.s[:, 14]).astype(int)

    def test_blind_pair_recovery_and_exchange(self):
        for order in (np.arange(16), np.arange(15, -1, -1)):
            s = self.s[:, order]
            one, two = shortlist(s, self.x[:, -2:], self.y)
            self.assertEqual(set(order[two[0]]), {3, 14})
            paths = proposals(s, self.x, self.y, 3, ['pair'])
            self.assertEqual(len(paths), 12)
            np.testing.assert_array_equal(evaluate(paths[0], s, self.x) >= .5, self.y)

    def test_existing_paths_are_immutable_and_available_to_later_search(self):
        first = proposals(self.s, self.x, self.y, 7, ['pair'])[0]
        archive = json.dumps(first)
        s, _ = forward(self.s, self.x, [first])
        second = proposals(s, self.x, self.y, 10, ['single'])[0]
        self.assertEqual(second['ids'], [self.s.shape[1]])
        paths = [first, second]
        _, p = forward(self.s, self.x, paths)
        np.testing.assert_array_equal(p[:, -1] >= .5, self.y)
        self.assertEqual(archive, json.dumps(first))
        with self.assertRaises(ValueError):
            forward(self.s, self.x, [second, first])

    def test_design_and_rejection(self):
        self.assertEqual(expand(self.s[:, :2], self.x[:, -2:]).shape, (192, 12))
        with self.assertRaises(ValueError):
            proposals(self.s, self.x, 3+self.y, 1, ['single'])
        with self.assertRaises(ValueError):
            shortlist(self.x, self.x[:, -2:], self.y)

    def test_new_expert_has_no_history(self):
        p = np.tile([.1, .9], (8, 1))
        cue = np.zeros(8, int)
        m = Memory(1)
        m.confirm(p, cue, p, cue, 0)
        risk, mass = m.recall(cue, 3)
        np.testing.assert_array_equal(risk, [0, 1, 0])
        np.testing.assert_array_equal(mass, [1, 1, 0])
        self.assertLess(m.recall(1-cue, 2)[1][0], 1.e-5)
        grown = np.column_stack((p, np.zeros(8)))
        m.adjust(grown)
        copy = Memory(1, json.loads(json.dumps(m.state())))
        np.testing.assert_array_equal(m.choose(grown, cue, 'memory'), copy.choose(grown, cue, 'memory'))
        with self.assertRaises(ValueError):
            copy.adjust(p)

    def test_practice_affects_only_its_target(self):
        p = np.tile([.2, .8], (8, 1))
        cue = np.zeros(8, int)
        m = Memory(2)
        m.confirm(p, cue, p, cue, 1)
        old = m.router.state()
        m.practice(0, 'apply')
        self.assertEqual(old, m.router.state())
        offsets = m.offset.tolist()
        self.assertLess(offsets[0], 0)
        m.practice(0, 'choice')
        self.assertEqual(offsets, m.offset.tolist())
        self.assertNotEqual(old, m.router.state())

    def test_challenges_seek_disagreement(self):
        p = np.tile([.5, .5], (12, 1))
        p[7:11] = [.1, .9]
        self.assertEqual(challenge(p, np.zeros(2)), [7, 8, 9, 10])

    def test_factorized_choice_restarts_and_does_not_modify_source(self):
        a = start('shared', 4, 4, 32)
        old = json.dumps(a)
        c, v = np.where(~np.eye(4, dtype=bool))
        likelihood = np.where(((c+v) % 2)[:, None], [[.01, .99]], [[.99, .01]])
        b = fit(a, c, v, likelihood, 24)
        d = fit(b, c, v, likelihood, 384)
        self.assertEqual(d, fit(a, c, v, likelihood, 384))
        self.assertEqual(json.dumps(a), old)
        self.assertEqual([choose(d, k, k) for k in range(4)], [0]*4)
