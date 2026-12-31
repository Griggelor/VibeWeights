"""Portable pair heads. Boundary votes, scalar oracle and changed records."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import unittest

import numpy as np

import compact11jn as runner
from vibeweights import compact11jn as codec

VERIFY = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/transfer11ji/verify_jn.py'


class IntegerCodec(unittest.TestCase):
    def test_signed_extremes_and_non_byte_widths(self):
        for n in (10, 45):
            for m in (1, 2, 8, 9, 32, 63, 64):
                v = 2**(m-1)
                rows = np.array([[max(-v, -2**63+1), v-1, 0, v-1]]*n, dtype=np.int64)
                data = codec.pack(rows)
                self.assertEqual(len(data), 39+n*(9+(3*m+7)//8))
                np.testing.assert_array_equal(codec.unpack(data), rows)

    def test_structural_errors_with_recomputed_digest(self):
        packet = codec.pack(np.zeros((10, 2), int))
        raw = packet[:-32]
        for offset, value in [(0, 0), (4, 9), (7, 0), (7, 2), (7, 65), (16, 128)]:
            changed = raw[:offset]+bytes([value])+raw[offset+1:]
            with self.assertRaises(ValueError):
                codec.unpack(changed+sha256(changed).digest())
        for data in (raw[:-1], raw[:20], raw+b'x'):
            with self.assertRaises(ValueError):
                codec.unpack(data+sha256(data).digest())
        with self.assertRaises(ValueError):
            codec.unpack(packet[:-1]+bytes([packet[-1] ^ 1]))

    def test_invalid_input_banks(self):
        for wrong in (np.zeros((10, 2)), np.zeros((45, 1), int), np.zeros((44, 2), int),
                      np.full((10, 2), -2**63, dtype=np.int64)):
            with self.assertRaises(ValueError):
                codec.pack(wrong)
        with self.assertRaises(ValueError):
            codec.reduce_votes(np.zeros((10, 2), int))


class Certified(unittest.TestCase):
    def test_floor_for_negative_intercept_and_zero_bias(self):
        rows = np.array([[6, -7], [6, -6], [0, -2], [0, 0], [-9, 8]]*9, int)
        reduced = codec.reduce_votes(rows)
        self.assertEqual(reduced[:5].tolist(), [[1, -2], [1, -1], [0, -2], [0, 0], [-1, 0]])
        signs, _, refined = codec.selective(np.array([[1]]), reduced)
        self.assertEqual(signs[0, :5].tolist(), [True, False, True, False, True])
        self.assertFalse(refined.any())

    def test_exact_fallback_at_zero_upper_bound(self):
        rows = np.array([[129, -129], [128, -129], [128, -130], [128, -128], [-129, 129]]*9)
        signs, rough, active = codec.selective(np.array([[1]]), rows)
        self.assertEqual(active[0, :5].tolist(), [True, True, False, False, True])
        self.assertEqual(signs[0, :5].tolist(), [False, True, True, False, False])
        self.assertTrue(rough[0, 0])

    def test_int64_guard_and_binary64_boundary(self):
        w = np.array([[2**53+1, -(2**53+2)]]*45)
        self.assertTrue(np.all(codec.direct(np.array([[1]]), w) == -1))
        self.assertTrue(codec.selective(np.array([[1]]), w)[0].all())
        with self.assertRaises(ArithmeticError):
            codec.direct(np.array([[255]]), w*10)
        with self.assertRaises(ArithmeticError):
            codec.selective(np.array([[1]]), np.array([[2**62, 2**62-1]]*45))

    def test_wrong_pixels_and_missing_axes(self):
        for x in (np.array([[256]]), np.array([[1.1]]), np.array([[-1]]),
                  np.empty((0, 1), int), np.array([[1, 2]])):
            with self.assertRaises(ValueError):
                codec.selective(x, np.ones((45, 2), int))

    def test_generated_scalar_oracle_and_batch_permutation(self):
        rng = np.random.default_rng(59)
        for bits in (8, 17, 29):
            w = rng.integers(-2**bits, 2**bits, (45, 11))*6
            w[:, -1] -= 1
            x = rng.integers(0, 256, (40, 10))
            expected = [[sum(a*b for a, b in zip(row, point+[1], strict=True)) < 0
                         for row in w.tolist()] for point in x.tolist()]
            bank = codec.unpack(codec.pack(codec.reduce_votes(w)))
            result = codec.selective(x, bank)
            np.testing.assert_array_equal(result[0], expected)
            self.assertFalse(np.any((result[0] != result[1]) & ~result[2]))
            for a, b in zip(result, codec.selective(x[::-1], bank), strict=True):
                np.testing.assert_array_equal(a, b[::-1])


class Integration(unittest.TestCase):
    def test_independent_bytes_paths_and_mutations(self):
        v = runpy.run_path(str(VERIFY))
        rng = np.random.default_rng(174)
        x, y = rng.integers(0, 256, (60, 10)), rng.integers(0, 10, 60)
        frames, expected = [], []
        for n in (10, 45):
            w = rng.integers(-10000, 10000, (n, 11))*12
            w[:, -1] += 5
            result = runner.measure(w, x, y, frames, expected)
            reference = v['summarize'](w, x, y)
            self.assertEqual(result, reference)
            for key in result:
                changed = json.dumps({**result, key: False}, sort_keys=True, separators=(',', ':'))
                with self.assertRaises(ValueError):
                    v['compare']((changed+'\n').encode(), reference)
        self.assertEqual(runner.isolated(frames, x), b''.join(expected))
