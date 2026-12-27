"""Independent exact sums for sparse, shared-label changes in a two-word comparison."""
from fractions import Fraction
import unittest

import numpy as np

from vibeweights.sparse11dl import ROW, choose, decode, encode, validate


class SparseSensitivity(unittest.TestCase):
    def test_wire_layout_ties_and_directed_rounding(self):
        x = np.zeros((2, 128))
        x[0, [0, 3, 10, 23, 80, 123]] = [-1., 1., -2., 2., -2., 1.]
        x[0, 126] = .50001
        x[0, 127] = -.50001
        x[1] = -1.e-12
        x[1, 0] = 1.e-12
        rows = encode(x)
        self.assertEqual(rows.dtype, ROW)
        self.assertLessEqual(ROW.itemsize, 32)
        self.assertEqual(rows['ids'][0].tolist(), [10, 23, 80, 0, 3, 123])
        self.assertEqual(rows['ids'][1].tolist(), list(range(6)))
        self.assertLess(float(rows['lo'][0]), -1.)
        self.assertGreater(float(rows['hi'][0]), 1.)
        self.assertEqual(rows['lo'][1], 0.)
        self.assertGreater(rows['hi'][1], 0.)
        self.assertEqual(rows.tobytes(), encode(x).tobytes())
        held = np.frombuffer(rows.tobytes(), ROW)
        for i in range(len(x)):
            score, lower, upper = decode(held[i:i+1])
            self.assertEqual(score, float(x[i].sum()))
            self.assertTrue(np.all(lower <= -2*x[i]))
            self.assertTrue(np.all(upper >= -2*x[i]))

    def test_exact_rational_mean_with_repeated_and_permuted_tokens(self):
        rng = np.random.default_rng(128)
        x = rng.normal(size=(9, 128)) * 2.**rng.integers(-27, 11, (9, 128))
        before = x.copy()
        rows = encode(x)
        np.testing.assert_array_equal(x, before)
        for ids in ([0], [1, 2, 0, 2, 2], [6, 8, 1, 5, 0, 6, 3, 4, 7]):
            score, low, high = decode(rows[ids])
            self.assertAlmostEqual(score, x[ids].sum(axis=1).mean())
            for j in range(128):
                exact = -2 * sum(Fraction(float(x[t, j])) for t in ids) / len(ids)
                self.assertLessEqual(Fraction(float(low[j])), exact)
                self.assertGreaterEqual(Fraction(float(high[j])), exact)
            _, rev_low, rev_high = decode(rows[ids[::-1]])
            np.testing.assert_array_equal(low, rev_low)
            np.testing.assert_array_equal(high, rev_high)

    def test_joint_flip_recovers_a_decision_independent_extrema_would_lose(self):
        x = np.zeros((2, 128))
        x[:, 127] = [20., 19.]
        x[0, :6] = 1.
        left, right = decode(encode(x[:1])), decode(encode(x[1:]))
        self.assertLess(left[0] + left[1].min(), right[0] + right[2].max())
        self.assertEqual(choose(left, right), 1)
        self.assertEqual(choose(right, left), -1)
        # Keep the score, but move the shared large contribution to another label.
        x[1, 126:128] = [19., 0.]
        self.assertIsNone(choose(left, decode(encode(x[1:]))))

    def test_explicit_retraining_signs_for_all_128_labels(self):
        rng = np.random.default_rng(231)
        weights = rng.normal(size=(16, 128))
        features = rng.normal(size=(20, 16))
        rows = encode(features @ weights)
        words = [[i, i, (i+1) % 20] for i in range(20)]
        summaries = [decode(rows[ids]) for ids in words]
        # Independently negate a column before summing weights and projecting.
        means = np.stack([features[ids].mean(axis=0) for ids in words])
        refits = [means @ weights.sum(axis=1)]
        for label in range(128):
            changed = weights.copy()
            changed[:, label] *= -1
            refits.append(means @ changed.sum(axis=1))
        direct = np.stack(refits, axis=1)
        released = declined = 0
        for i, a in enumerate(summaries):
            for j, b in enumerate(summaries[:i]):
                gap = direct[i] - direct[j]
                verdict = choose(a, b)
                if verdict is not None:
                    self.assertTrue(np.all(gap*verdict > 1e-9))
                    released += 1
                else:
                    declined += 1
        self.assertGreater(min(released, declined), 0)

    def test_no_flip_and_tolerance_are_mandatory(self):
        zero = np.zeros(128)
        right = (0., zero, zero)
        for sign in (-1, 1):
            self.assertIsNone(choose((sign*1e-9, zero, zero), right))
            self.assertEqual(choose((sign*1.001e-9, zero, zero), right), sign)
        with np.errstate(all='raise'):
            empty = decode(encode(np.zeros((1, 128))))
            self.assertIsNone(choose(empty, empty))
        positive = np.full(128, 3.)
        self.assertIsNone(choose((-1., positive, positive), right))

    def test_invalid_inputs_and_corrupt_rows(self):
        x = np.zeros((2, 128))
        for bad in (x[:0], x[0], x[:, :-1], x.astype('f'), x.tolist(), x+np.nan, x+32752.):
            with self.assertRaises(ValueError):
                encode(bad)
        for field, value in [('ids', 128), ('ids', 1), ('values', np.nan), ('values', 65504.),
                             ('score', np.inf), ('lo', .5), ('hi', -.5)]:
            rows = encode(x)
            rows[field].flat[0] = value
            for check in (validate, decode):
                with self.assertRaises(ValueError):
                    check(rows)
        for bad in (x, encode(x)[:0], encode(x).reshape(1, 2)):
            with self.assertRaises(ValueError):
                decode(bad)
        good = decode(encode(x))
        for bad in ((np.nan, *good[1:]), (1., x[0]+1, x[0]), (1., x[0], x[0, :-1])):
            with self.assertRaises(ValueError):
                choose(good, bad)
