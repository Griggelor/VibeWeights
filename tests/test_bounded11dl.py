"""Exact rational oracles for the nine-exception wire format."""
from fractions import Fraction
import unittest

import numpy as np

from vibeweights.bounded11dl import ROW, choose, decode, encode, validate


class Bounded(unittest.TestCase):
    def test_wire_and_directed_tail_rounding(self):
        parts = np.zeros((1, 128))
        parts[0, 119:] = np.arange(1., 10.) * -1
        parts[0, 127] = 9.
        parts[0, :2] = [.50001, -.50001]
        r = encode(parts)
        self.assertEqual(ROW.itemsize, 32)
        self.assertEqual(r['ids'][0].tolist(), [255, *range(126, 118, -1)])
        self.assertEqual(r['values'][0].tolist(), [255*i//9 for i in range(9, 0, -1)])
        self.assertEqual(r['scale'][0], 18.)
        self.assertLess(float(r['lo'][0]), -1.)
        self.assertGreater(float(r['hi'][0]), 1.)
        score, lo, hi = decode(np.frombuffer(r.tobytes(), ROW))
        self.assertEqual(score, parts.sum())
        self.assertTrue(np.all(lo <= -2*parts[0]))
        self.assertTrue(np.all(hi >= -2*parts[0]))

    def test_every_integer_boundary_and_neighbors(self):
        # A rounded product can equal the next integer while the exact ratio is smaller.
        cuts = np.arange(1., 255.)/255
        values = np.concatenate([np.nextafter(cuts, 0.), cuts, np.nextafter(cuts, 1.)])
        parts = np.zeros((len(values), 128))
        parts[:, 127], parts[:, 3] = -.5, values/2
        r = encode(parts)
        expected = [int(Fraction(float(v))*255) for v in values]
        np.testing.assert_array_equal(r['values'][:, 1], expected)
        self.assertTrue(any(int(v*255) != e for v, e in zip(values, expected)))
        for i in range(0, len(r), 29):
            _, lo, hi = decode(r[i:i+1])
            self.assertLessEqual(lo[3], -values[i])
            self.assertGreaterEqual(hi[3], -values[i])

    def test_exact_mixed_scales_repeated_rows_and_extremes(self):
        rng = np.random.default_rng(411)
        x = rng.uniform(-1, 1, (12, 128))*2.**np.arange(-27, 9, 3)[:, None]
        x[0] = 0.
        x[1, 127] = 32752.
        x[2] = np.nextafter(0., 1.)
        x[3, 0] = -.50001
        with np.errstate(all='raise'):
            rows = encode(x)
            self.assertEqual(rows['scale'][0], 0.)
            self.assertEqual(rows['scale'][1], 65504.)
            self.assertEqual(float(rows['scale'][2]), 2.**-24)
            self.assertGreater(float(rows['scale'][3]), 1.00002)
            for ids in ([0], [1], [2], [3], [0, 1, 3, 4, 3], list(range(12))*4):
                _, low, high = decode(rows[ids])
                for i in range(128):
                    change = -2 * sum(Fraction(float(x[t, i])) for t in ids) / len(ids)
                    self.assertLessEqual(Fraction(float(low[i])), change)
                    self.assertGreaterEqual(Fraction(float(high[i])), change)

    def test_shared_flips_exhaustive(self):
        parts = np.random.default_rng(4).normal(size=(20, 128))
        rows = encode(parts)
        words = [decode(rows[i:i+2]) for i in range(0, 20, 2)]
        exact = []
        for i in range(0, 20, 2):
            trials = [parts[i:i+2].sum(axis=1).mean()]
            for j in range(128):
                changed = parts[i:i+2].copy()
                changed[:, j] *= -1
                trials.append(changed.sum(axis=1).mean())
            exact.append(np.array(trials))
        accepted = 0
        for i, a in enumerate(words):
            for j, b in enumerate(words[:i]):
                decision = choose(a, b)
                if decision is not None:
                    self.assertTrue(np.all((exact[i]-exact[j])*decision > 1e-9))
                    accepted += 1
        self.assertTrue(0 < accepted < 45)

    def test_corruption_and_input_rejection(self):
        x = np.zeros((1, 128))
        for bad in (x[:0], x[0], x.astype('f'), x+np.nan, x-32753., x[:, :-1]):
            with self.assertRaises(ValueError):
                encode(bad)
        for field, value in [('scale', -1.), ('scale', np.inf), ('score', np.nan), ('hi', -1.),
                             ('ids', 129), ('lo', 1.), ('values', 1), ('hi', .01)]:
            rows = encode(x)
            rows[field].flat[0] = value
            for check in (validate, decode):
                with self.assertRaises(ValueError):
                    check(rows)
