import random
import unittest

from vibeweights.induce12 import fit, predict


class InductionTests(unittest.TestCase):
    def test_signed_dense_transfer_and_order(self):
        for seed in range(10):
            rng = random.Random(seed)
            xs = [tuple(rng.randint(-8, 8) for _ in range(3)) for _ in range(32)]
            ys = [-7 + 4*i - j - 3*k for i, j, k in xs]
            ys[::3] = [1000 + i for i in range(len(ys[::3]))]
            coeff = fit(xs, ys)
            self.assertEqual(coeff, (-7, 4, -1, -3))
            self.assertEqual(fit(xs[::-1], ys[::-1]), coeff)
            self.assertEqual(predict(coeff, (13, -20, 12)), 29)
            self.assertTrue(all(type(v) is int for v in coeff))

    def test_sparse_and_redundant_features(self):
        xs = [(a, 2*a, 0) for a in range(-10, 11)]
        ys = [-6*a for a, _, _ in xs]
        self.assertEqual(fit(xs, ys), (0, 0, -3, 0))
        self.assertEqual(fit(xs, [0]*len(xs)), (0, 0, 0, 0))

    def test_weighted_minority_changes_decision(self):
        xs = [(0, 0, 0)] * 3
        self.assertEqual(fit(xs, [1, 1, 5]), (1, 0, 0, 0))
        self.assertEqual(fit(xs, [1, 1, 5], [1., 1., 3.]), (5, 0, 0, 0))

    def test_minimal_basis(self):
        xs = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)]
        self.assertEqual(fit(xs, [1, 4, -2, 2]), (1, 3, -3, 1))

    def test_high_confidence_basis_amid_many_wrong_labels(self):
        xs = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)]
        xs += [(i, 3, 7) for i in range(80)]
        ys = [1, 4, -2, 2] + [300] * 80
        weights = [100.] * 4 + [1.] * 80
        self.assertEqual(fit(xs, ys, weights), (1, 3, -3, 1))
        self.assertNotEqual(fit(xs, ys), (1, 3, -3, 1))

    def test_reject_bad_training_data(self):
        xs = [(2, 3, 4)]
        for args in [([], []), (xs, []), (xs, [2], []), ([(1, 2)], [1]),
                     (xs, [True]), (xs, [1.1]), ([(2, False, 4)], [3]),
                     (xs, [2**52]), ([(2**52, 1, 1)], [3])]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                fit(*args)
        for w in [0, -1., float('nan'), float('inf'), True, '3']:
            with self.subTest(w=w), self.assertRaises(ValueError):
                fit(xs, [1], [w])

    def test_prediction_validation_and_no_overflow(self):
        self.assertEqual(predict((1, 2**40, 0, 0), (2**40, 0, 0)), 1 + 2**80)
        for coeff, x in [((1, 2, 3), (2, 3, 4)), ((1, 2, 3, 4), (1, 2)),
                         ((1, 2, 3, 4), (0, False, 2))]:
            with self.assertRaises(ValueError):
                predict(coeff, x)
