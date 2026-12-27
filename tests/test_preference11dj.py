"""Cross the package boundary and route only the intended candidate count."""
from hashlib import sha256
from pathlib import Path
import string
import tempfile
import unittest

import numpy as np

from vibeweights import fold11dj as dj
from vibeweights.roles11dg import RoleReader


class Package(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'test.vw'
        self.words = list(string.ascii_lowercase)
        self.data = np.zeros((26, 3))
        self.data[0] = [3., -1., 1.]
        self.blob = dj.pack(self.words, self.data)

    def load(self, blob, pin=None):
        self.path.write_bytes(blob)
        return dj.Preference(self.path, pin or sha256(blob).hexdigest())

    def test_multi_piece_and_preserve_unambiguous(self):
        reader = RoleReader((2, 1, 2), frozenset('s'), frozenset(['is']))
        h = self.load(self.blob)
        np.testing.assert_array_equal(h.score('ab'), [1.5, -.5, .5])
        self.assertEqual(h.discover(reader, 'By cups Al asks Bo', ('Bo', 'Al')), ('Al', 'asks', 'Bo'))
        self.assertEqual(h.discover(reader, 'Al helps Bo', ('Al', 'Bo')), ('Al', 'helps', 'Bo'))
        for s in ('Al asks Bo near lamps', 'Al asks Bo near cups and pots', 'Al asks Al near cups'):
            self.assertIsNone(h.discover(reader, s, ('Al', 'Bo')))
        with self.assertRaises(ValueError):
            h.rows[1] = 4

    def test_reject_renumbering_corruption_and_inconsistent_bounds(self):
        with self.assertRaises(ValueError):
            self.load(self.blob[:-1], sha256(self.blob).hexdigest())
        for broken in (self.blob[:-1], self.blob+b'x', b'\xff'*10,
                       self.blob.replace(b'"b"', b'"a"'),
                       self.blob[:-8]+np.array([-2.], '<f8').tobytes()):
            with self.assertRaises(ValueError):
                self.load(broken)
        self.data[1, 1] = np.nan
        with self.assertRaises(ValueError):
            dj.pack(self.words, self.data)

    def test_projection_under_real_reader_budget_including_last_partial_chunk(self):
        import json
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
        from lexical11dj import fold_rows
        from vibeweights import native11cr as cr
        from vibeweights.tensor11cn import SafeTensorSet
        count = 1025
        raw = bytearray()
        header = {}
        values = (np.arange(count) % 256).astype('u1')
        for field, kind, array in (
                ('weight', 'U32', np.repeat(values[:, None], 2048, axis=1).view('<u4')),
                ('scales', 'BF16', np.full((count, 32), 0x3f80, '<u2')),
                ('biases', 'BF16', np.zeros((count, 32), '<u2'))):
            start = len(raw)
            raw.extend(array.tobytes())
            header[cr.EMBED+'.'+field] = dict(dtype=kind, shape=array.shape, data_offsets=[start, len(raw)])
        info = json.dumps(header).encode()
        self.path.write_bytes(len(info).to_bytes(8, 'little')+info+raw)
        weights = np.zeros((2048, 2))
        weights[0] = [2., -1.]
        with SafeTensorSet([self.path], max_bytes=2 << 20) as source:
            with self.assertRaisesRegex(ValueError, 'per-array budget'):
                cr.affine8(source, cr.EMBED, 64)
            rows = fold_rows(source, count, weights)
            np.testing.assert_array_equal(rows, values[:, None]*np.array([[1., -4., 2.]]))
