"""Scalar little-endian DD fixtures, independent of the model and saved embedding tables."""
from hashlib import sha256
from pathlib import Path
import string
import struct
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from vibeweights.geometry11dd import Geometry, compress, pack_rows, unpack_rows


def _fixture(bits, shift):
    """Emit known codes by assembling one Python integer, without NumPy bit operations."""
    low, step, values = [], [], []
    payload = 0
    maximum = 2**bits - 1
    for group in range(32):
        minimum = group - 16 + shift
        scale = (1, .125, 2, .5)[group % 4]
        low.append(minimum)
        step.append(scale)
        for column in range(64):
            i = 64*group + column
            # One constant group. Force both extrema in every other group.
            code = 0 if group == 0 or column == 0 else (
                maximum if column == 63 else (i*37 + shift) % (maximum + 1))
            payload += code * 2**(i*bits)
            values.append(minimum + scale*code)
    raw = struct.pack('<64f', *low, *step) + payload.to_bytes(256*bits, 'little')
    return np.array(values, np.float32), raw


class Front:
    """Sparse original ids. 'bc' has priority over 'ab' regardless of insertion order."""
    def __init__(self):
        tokens = [b' ', b'abcD', b'bc', b' abc', b'ab', b'A'] + [
            bytes([ch]) for ch in string.ascii_lowercase.encode()]
        self.ranks = dict(reversed([(token, 7+5*i) for i, token in enumerate(tokens)]))
        self.rows = {}
        self.read = []
        for token, idx in self.ranks.items():
            if token.isalpha() and token.islower():
                row = np.zeros(2048, np.float32)
                if token in (b'a', b'c'):
                    row[0] = 1.
                elif token == b'bc':
                    row[2047] = 3.
                else:
                    row[2047] = 1.
                self.rows[idx] = row

    def embeddings(self, ids):
        self.read.extend(ids)
        return np.stack([self.rows[i] for i in ids])


def _counts():
    counts = np.zeros((32, 4), dtype='<u4')
    counts[9, 2] = 13
    return counts


class GeometryContract(unittest.TestCase):
    def test_exact_bytes_all_widths_and_cross_byte_carries(self):
        for bits in range(2, 9):
            with self.subTest(bits=bits):
                rows, raw = zip(*[_fixture(bits, shift) for shift in (0, 7)])
                x = np.stack(rows)
                expected = np.frombuffer(b''.join(raw), 'u1').reshape(2, -1)
                encoded = pack_rows(x, bits)
                self.assertEqual(encoded.dtype, np.uint8)
                self.assertEqual(encoded.shape, (2, 256 + 256*bits))
                np.testing.assert_array_equal(encoded, expected)
                np.testing.assert_array_equal(pack_rows(np.asfortranarray(x), bits), expected)
                decoded = unpack_rows(expected, bits)
                self.assertEqual(decoded.dtype, np.float32)
                np.testing.assert_array_equal(decoded, x)
                np.testing.assert_array_equal(x, np.stack(rows))

    def test_rounding_and_row_limit(self):
        x = np.zeros((256, 2048), np.float32)
        x[:, :6] = [-3., -2.51, -2.49, -.51, -.49, 0.]
        x[-1, -64:] = -7.
        decoded = unpack_rows(pack_rows(x, 2), 2)
        np.testing.assert_array_equal(decoded[0, :6], [-3., -3., -2., -1., 0., 0.])
        np.testing.assert_array_equal(decoded[-1, -64:], -7.)
        self.assertLessEqual(np.abs(decoded - x).max(), .5)

    def test_invalid_width_shape_type_and_nonfinite_data(self):
        x = np.zeros((1, 2048), np.float32)
        raw = pack_rows(x, 4)
        for bits in (1, 9, 4., True):
            with self.assertRaises(ValueError):
                pack_rows(x, bits)
            with self.assertRaises(ValueError):
                unpack_rows(raw, bits)
        for bad in (x[0], x[:, :-1], x[:0], x.astype(float), x.tolist(),
                    np.zeros((257, 2048), np.float32), np.full_like(x, np.nan)):
            with self.assertRaises(ValueError):
                pack_rows(bad, 4)
        for bad in (raw[0], raw[:, :-1], raw[:0], raw.astype(np.int8), raw.tolist(),
                    np.zeros((257, raw.shape[1]), np.uint8)):
            with self.assertRaises(ValueError):
                unpack_rows(bad, 4)
        for offset, value in ((0, np.inf), (124, np.nan), (128, 0.), (252, -1.)):
            changed = raw.copy()
            changed[0, offset:offset+4] = np.frombuffer(struct.pack('<f', value), 'u1')
            with self.assertRaises(ValueError):
                unpack_rows(changed, 4)

    def test_filtered_rank_equivalence_detachment_and_integrity(self):
        front, counts = Front(), _counts()
        raw = compress(front, counts)
        self.assertEqual(front.read, sorted(front.rows))
        # Each lost bit saves 256 bytes per retained rank. One-digit width metadata
        # makes all seven exact thresholds calculable from the unrestricted size.
        for bits in range(2, 9):
            budget = len(raw) - (8-bits)*256*len(front.rows)
            with patch('vibeweights.geometry11dd.LIMIT', budget):
                self.assertEqual(len(compress(front, counts)), budget)
            with patch('vibeweights.geometry11dd.LIMIT', budget-1):
                if bits == 2:
                    with self.assertRaises(ValueError):
                        compress(front, counts)
                else:
                    self.assertEqual(len(compress(front, counts)), budget-256*len(front.rows))
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'small.dd'
            path.write_bytes(raw)
            digest = sha256(raw).hexdigest()
            model = Geometry.load(path, digest)
            self.assertEqual(model.bits, 8)
            self.assertEqual(model.ranks, {word: i for i, word in enumerate(
                [b'bc', b'ab'] + [bytes([v]) for v in string.ascii_lowercase.encode()])})
            np.testing.assert_array_equal(model.counts, counts)
            for damaged in (raw[:-1], raw+b'!'):
                path.write_bytes(damaged)
                with self.assertRaises(ValueError):
                    Geometry.load(path, sha256(damaged).hexdigest())
            path.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
            with self.assertRaises(ValueError):
                Geometry.load(path, digest)
        del front
        counts.fill(0)
        expected = np.zeros(2048)
        expected[[0, -1]] = [1., 3.]
        np.testing.assert_allclose(model.vector('abc'), expected/np.sqrt(10), atol=1e-7, rtol=0.)
        rules = (('Al', 'a', 'Bo', False), ('Al', 'b', 'Bo', True))
        facts = (('Al', 'c', 'Bo'), ('Bo', 'd', 'Al'))
        self.assertEqual(model.predict(rules, facts, False), 2)
        self.assertEqual(model.predict(rules, facts[::-1], False), 2)
        self.assertIsNone(model.predict(rules, facts, True))
        for bad in ('', ' abc', 'a b', 'abcD', 'a'*65):
            with self.assertRaises(ValueError):
                model.vector(bad)

    def test_duplicate_invalid_and_missing_ranks(self):
        for rank in (-1, True, 2.5, Front().ranks[b'b'], Front().ranks[b'A']):
            front = Front()
            front.ranks[b'a'] = rank
            with self.subTest(rank=rank), self.assertRaises(ValueError):
                compress(front, _counts())
        front = Front()
        del front.ranks[b'z']
        with self.assertRaises(ValueError):
            compress(front, _counts())
