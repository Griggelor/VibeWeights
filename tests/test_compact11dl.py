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
