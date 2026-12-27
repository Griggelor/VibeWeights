"""Rank order, composite words, corruption and donor-free preferences."""
from pathlib import Path
import tempfile
import unittest
from hashlib import sha256
from string import ascii_lowercase

import numpy as np

from vibeweights.compact11dl import SparsePreference, pack
from vibeweights.sparse11dl import encode


class SparseHead(unittest.TestCase):
    def test_roundtrip_compound_and_corruption(self):
        parts = np.zeros((27, 128))
        parts[-1, :] = .02
        parts[0, 0] = 4.
        words = list(ascii_lowercase)+['ab']
        blob = pack(words, encode(parts))
        with tempfile.TemporaryDirectory() as work:
            path = Path(work)/'only.vw'
            path.write_bytes(blob)
            head = SparsePreference(path, sha256(blob).hexdigest())
            self.assertEqual(head.select('abc', 'xyz'), 'abc')
            self.assertEqual(head.select('xyz', 'abc'), 'abc')
            self.assertIsNone(head.select('a', 'd'))
            self.assertIsNone(head.select('abc', 'abc'))
            self.assertFalse(head.rows.flags.writeable)
            for bad in (blob[:-1], blob.replace(b'"ab"', b'"aa"'), blob+b'0'):
                path.write_bytes(bad)
                with self.assertRaises(ValueError):
                    SparsePreference(path, sha256(blob).hexdigest())
            with self.assertRaises(ValueError):
                pack(words[:-1], encode(parts))

    def test_exact_common_contribution_cancels_for_unequal_lengths(self):
        from vibeweights import bounded11dl
        from vibeweights.compact11dl import BoundedPreference
        parts = np.zeros((26, 128))
        parts[0, 0] = 9.
        parts[1] = .01
        with tempfile.TemporaryDirectory() as work:
            for cls, codec in [(SparsePreference, encode), (BoundedPreference, bounded11dl.encode)]:
                blob = pack(list(ascii_lowercase), codec(parts))
                path = Path(work)/'head.vw'
                path.write_bytes(blob)
                head = cls(path, sha256(blob).hexdigest())
                self.assertIsNone(head.cancelled('abc', 'aabbcc'))
                self.assertEqual(head.cancelled('ab', 'aacc'), 1)
                self.assertEqual(head.cancelled('aacc', 'ab'), -1)
                self.assertIsNone(head.cancelled('ab', 'acc'))
                self.assertEqual(head.cancelled('b', 'c'), 1)
                with self.assertRaises(ValueError):
                    other = SparsePreference if cls is BoundedPreference else BoundedPreference
                    other(path, sha256(blob).hexdigest())
