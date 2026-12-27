from hashlib import sha256
from pathlib import Path
import tempfile
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from context11dk import BOTH, NAMES, material, position, probes
from vibeweights.neighbors11dk import Neighbors
from vibeweights.roles11dg import RoleReader


class LocalContext(unittest.TestCase):
    def setUp(self):
        self.reader = RoleReader((2, 1, 2), frozenset('s'), frozenset({'is', 'as'}))
        self.head = Neighbors.fit(self.reader, material())

    def test_order_and_masking(self):
        blob = self.head.pack()
        self.assertNotIn(b'jan', blob)
        self.assertEqual(blob, Neighbors.fit(self.reader, reversed(list(material()))).pack())
        for v, n in zip(BOTH, BOTH[1:]+BOTH[:1]):
            for group, text in probes('Pia', v, 'Leo', n):
                known = self.reader.read(text, NAMES, v)
                self.assertEqual(known, ('Pia', v, 'Leo'))
                positional = position(self.reader, text, 'distance')
                self.assertEqual(positional is None, group == 'tie')
                self.assertEqual(positional == known, group == 'far')
                self.assertEqual(self.head.discover(self.reader, text, NAMES),
                                 self.head.discover(self.reader, text, NAMES[::-1]))

    def test_roundtrip_tie_unavailable_and_preservation(self):
        with tempfile.TemporaryDirectory() as work:
            p = Path(work)/'ctx'
            p.write_bytes(self.head.pack())
            pin = sha256(p.read_bytes()).hexdigest()
            saved = Neighbors.load(p, pin)
            p.write_bytes(p.read_bytes()+b' ')
            with self.assertRaises(ValueError):
                Neighbors.load(p, pin)
        self.assertEqual(saved.discover(self.reader, 'Leo guards Pia', NAMES), ('Leo','guards','Pia'))
        self.assertIsNone(saved.discover(self.reader, 'Leo guards guards Pia', NAMES))
        self.assertIsNone(saved.discover(self.reader, 'Leo guards Pia near coaches and judges', NAMES))
        self.assertIsNone(saved.discover(self.reader, 'Leo can see guards or judges in town near Pia', NAMES))
        with self.assertRaises(ValueError):
            Neighbors.fit(self.reader, [('Leo guards Pia near coaches', NAMES, 'judges')])
