"""Primal-space ridge and explicit retraining under each single changed annotation."""
import unittest

import numpy as np

from vibeweights.fold11dj import choose, fit, project


X = np.array([[1., 3., 1.], [2., 2., 3.], [-1., 4., 5.], [3., 1., 0.],
              [1., 3., 1.], [-3., -2., 1.], [-2., 1., 0.], [3., 0., -1.]])
Y = np.array([1., 1., -1., 1., 1., -1., -1., 1.])


def _primal(x, y):
    # Express the regularizer in the units of the original features. Solve the
    # augmented least-squares system directly without forming a sample Gram matrix.
    centered = x - x.mean(axis=0)
    penalty = .1 * sum(row @ row for row in centered) / len(x)
    design = np.vstack((centered, np.sqrt(penalty)*np.eye(x.shape[1])))
    target = np.concatenate((y, np.zeros(x.shape[1])))
    return np.linalg.lstsq(design, target, rcond=None)[0]


def _retrained(x, y):
    directions = [_primal(x, y)]
    for i in range(len(x)):
        changed = y.copy()
        changed[i] *= -1
        directions.append(_primal(x, changed))
    return np.stack(directions, axis=1)


class Fold(unittest.TestCase):
    def test_individual_columns_from_primal_refits(self):
        for x in (X, np.column_stack((X, X**2, 3*X, np.ones(len(X))))):
            expected = _retrained(x, Y)
            weights = fit(x.copy(), Y.copy())
            self.assertEqual(weights.shape, (x.shape[1], len(x)))
            np.testing.assert_allclose(weights.sum(axis=1), expected[:, 0], atol=2e-13, rtol=0.)
            np.testing.assert_allclose(weights, (expected[:, :1]-expected[:, 1:])/2,
                                       atol=2e-13, rtol=0.)

    def test_offset_scale_reordering_sign_and_collinear_data(self):
        w = fit(X, Y)
        order = [4, 0, 7, 2, 3, 5, 6, 1]
        np.testing.assert_allclose(fit(X[order], Y[order]), w[:, order], atol=1e-13, rtol=0.)
        np.testing.assert_allclose(fit(X*8 + [100., -50., 70.], Y)*8, w, atol=1e-13, rtol=0.)
        np.testing.assert_allclose(fit(X, -Y), -w, atol=1e-13, rtol=0.)
        # Four samples on one axis. Their signed contributions are all +1/4.1.
        x = np.array([[2., 0.], [2., 0.], [-2., 0.], [-2., 0.]])
        folded = project(x, fit(x, np.array([1., 1., -1., -1.])))
        np.testing.assert_allclose(folded[[0, 2]], np.array([[4., -2., 0.], [-4., 0., 2.]])/4.1,
                                   atol=1e-13, rtol=0.)
        self.assertEqual(choose(folded[0], folded[2], stable=True), 1)
        self.assertEqual(choose(folded[2], folded[0], stable=True), -1)

    def test_projection_extrema_and_averaged_words_cover_all_flips(self):
        rows = np.array([[1., -1., 2.], [3., 2., -1.], [0., 0., 0.], [-2., 4., 3.],
                         [-3., 0., -1.], [1., 3., 5.], [4., -2., 0.]])
        projected = project(rows, fit(X, Y))
        direct = rows @ _retrained(X, Y)
        change = direct - direct[:, :1]
        expected = np.column_stack((direct[:, 0], change.min(axis=1), change.max(axis=1)))
        np.testing.assert_allclose(projected, expected, atol=1e-13, rtol=0.)
        stable, uncertain, wider = 0, 0, 0
        words = [[0, 1], [1, 2, 1], [0, 3, 4], [4, 5], [6], [2]]
        for left in words:
            for right in words:
                a, b = projected[left].mean(axis=0), projected[right].mean(axis=0)
                changes = direct[left].mean(axis=0) - direct[right].mean(axis=0)
                lo = a[0] + a[1] - b[0] - b[2]
                hi = a[0] + a[2] - b[0] - b[1]
                self.assertGreaterEqual(changes.min(), lo-1e-13)
                self.assertLessEqual(changes.max(), hi+1e-13)
                wider += int(changes.min() > lo+1e-6 and changes.max() < hi-1e-6)
                raw = None if abs(changes[0]) <= 1e-9 else (1 if changes[0] > 0 else -1)
                self.assertEqual(choose(a, b, stable=False), raw)
                actual = choose(a, b, stable=True)
                self.assertEqual(actual, 1 if lo > 1e-9 else -1 if hi < -1e-9 else None)
                if actual is not None:
                    stable += 1
                    self.assertTrue(np.all(actual*changes > 1e-9))
                elif raw is not None:
                    uncertain += 1
        self.assertGreater(min(stable, uncertain, wider), 0)

    def test_inclusive_tolerance_both_directions_and_unequal_intervals(self):
        zero = np.zeros(3)
        for sign in (-1, 1):
            for value in (0., 1e-9, np.nextafter(1e-9, np.inf)):
                v = np.array([sign*value, 0., 0.])
                for stable in (False, True):
                    self.assertEqual(choose(v, zero, stable=stable), sign if value > 1e-9 else None)
        left = np.array([7., -3., .1])
        for gain, expected in ((1., 1), (2., None), (6., None)):
            right = np.array([2., -.01, gain])
            self.assertEqual(choose(left, right, stable=False), 1)
            self.assertEqual(choose(left, right, stable=True), expected)
            self.assertEqual(choose(right, left, stable=True), -1 if expected else None)

    def test_invalid_training_and_queries(self):
        for x, y in ((X, Y[:-1]), (X, Y[:, None]), (np.ones_like(X), Y),
                     (np.full_like(X, np.nan), Y), (X, np.zeros_like(Y)),
                     (X, np.full_like(Y, np.inf))):
            with self.assertRaises(ValueError):
                fit(x, y)
        for rows in (X[0], X[:, :2], np.full_like(X, np.nan)):
            with self.assertRaises(ValueError):
                project(rows, fit(X, Y))
        for bad in (np.zeros(2), np.array([np.nan, 0., 0.]), np.array([0., .1, 1.]),
                    np.array([0., -1., -.1])):
            with self.assertRaises(ValueError):
                choose(bad, np.zeros(3), stable=True)
