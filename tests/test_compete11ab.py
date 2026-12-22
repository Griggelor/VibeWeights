import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.compete11ab import dream, shortlist, soft_dream
    from vibeweights.factors11aa import start, fit


@unittest.skipIf(np is None, 'optional NumPy')
class CompeteTest(unittest.TestCase):
    def test_shortlist_uses_only_observed_likelihood(self):
        c = np.array([0, 1])
        v = np.array([0, 1])
        p = np.array([[.99, .01], [.01, .99]])
        good = {'kind': 'table', 'step': 0, 'arrays': [
            [[0.], [0.]], [[0., 0.]], [[-8., 0.], [0., 8.]]]}
        bad = {'kind': 'table', 'step': 0, 'arrays': [
            [[0.], [0.]], [[0., 0.]], [[8., 0.], [0., -8.]]]}
        selected, losses = shortlist([good, good, bad], c, v, p)
        self.assertEqual(len(selected), 2)
        self.assertLess(losses[0], losses[2])

    def test_disagreement_and_shuffled_tie(self):
        def model(vals):
            return {'kind': 'table', 'step': 0, 'arrays': [[[0.]], [[0., 0., 0.]], [vals]]}
        models = [model([-1, 1, 1]), model([1, 1, -1])]
        pair, scores = dream(models, [(0, 0), (0, 1), (0, 2)], [2, 0, 1])
        self.assertEqual(scores, [1, 0, 1])
        self.assertEqual(pair, (0, 2))

    def test_soft_variance_can_break_hard_tie(self):
        def model(vals):
            return {'kind': 'table', 'step': 0, 'arrays': [[[0.]], [[0., 0.]], [vals]]}
        models = [model([-4, -1]), model([4, 1])]
        pair, var, ties = soft_dream(models, [(0, 0), (0, 1)], [1, 0])
        self.assertEqual(pair, (0, 0))
        self.assertGreater(var[0], var[1])
        self.assertEqual(ties, 1)

    def test_fit_restart_and_source_immutable(self):
        init = start('shared', 2, 2, 9)
        c = np.array([0, 0, 1, 1])
        v = np.array([0, 1, 0, 1])
        p = np.array([[.9, .1], [.1, .9], [.1, .9], [.9, .1]])
        partial = fit(init, c, v, p, 12)
        full = fit(init, c, v, p, 24)
        self.assertEqual(full, fit(partial, c, v, p, 24))
        self.assertEqual(init['step'], 0)


if __name__ == '__main__':
    unittest.main()
