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
