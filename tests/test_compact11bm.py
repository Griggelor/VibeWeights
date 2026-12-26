"""Portable model contract and an actual donor-free inference restart."""
import lzma
import math
import unittest

from compact11bm import BA, BB, ROOT, build, isolated, scale_code
from vibeweights.child11ba import Child
from vibeweights.compact11bm import Compact, LIMIT, MAGIC
from vibeweights.compiler11bb import decision


class CompactTransfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ba = (BA / "protected.json").read_bytes()
        cls.bb = (BB / "extension.json").read_bytes()
        cls.blob, cls.sizes = build(cls.ba, cls.bb)
        cls.child = Compact.from_bytes(cls.blob)

    def test_lossless_links(self):
        donor = Child.load(BA / "protected.json")
        self.assertEqual(list(self.child.names), donor.names)
        self.assertEqual(set(self.child._links), set(donor.lexicon))
        self.assertEqual(len(self.child._rows), len({tuple(r) for _, r in donor.lexicon.values()}))
        self.assertLess(self.sizes["model"], self.sizes["dense_xz"])
        self.assertLess(self.sizes["directions"] * 2, self.sizes["features"])
        for key, (scale, weights) in donor.lexicon.items():
            value, row = self.child._links[key]
            self.assertEqual(value, scale)
            self.assertEqual(list(self.child._rows[row]), weights)

    def test_invalid_donors_and_rounding(self):
        for ba, bb in ((self.ba + b" ", self.bb), (self.ba, self.bb[:-5])):
            with self.assertRaises(ValueError):
                build(ba, bb)
        with self.assertRaises(ValueError):
            scale_code(0.000123456789123)

    def test_corruption_and_repacked_wrong_state(self):
        raw = lzma.decompress(self.blob[len(MAGIC):])
        altered = raw[:-1] + bytes([raw[-1] ^ 1])
        for bad in (b"", self.blob[:-1], self.blob + b"\0", self.blob + self.blob,
                    MAGIC + lzma.compress(altered), MAGIC + lzma.compress(b"a" * (LIMIT+1))):
            with self.assertRaises(ValueError):
                Compact.from_bytes(bad)

    def test_input_boundaries_and_abstention(self):
        for bad in (None, "", "x"*501):
            with self.assertRaises(ValueError):
                self.child.decision(bad)
        self.assertEqual(self.child.decision("123!"), ("open", -1, 0.))
        self.assertEqual(self.child.decision("x"*500), ("open", -1, 0.))
        self.assertEqual(self.child.decision("X Y Plus-Ausgang der X-Messung")[0], "ask")
        self.assertIsNone(self.child.calculate(2, 0., 0.))
        for bad in (1.001, -1.001, math.inf, math.nan):
            with self.assertRaises(ValueError):
                self.child.calculate(38, bad, 0.)

    def test_isolated_and_counterexamples(self):
        words = ["Plus-Ausgang der X-Messung", "Null im Z-Basistest", "123", "Straße",
                 "STrASSe", "X Y Plus-Ausgang der X-Messung", "42! " * 120]
        folder = ROOT / "tmp/bm"
        folder.mkdir(parents=True, exist_ok=True)
        result = isolated(self.blob, words, [[0., 0.], [1., -1.]], folder)
        donor = Child.load(BA / "protected.json")
        self.assertEqual(result["routes"], [list(decision(donor, t, .5029515944136178)) for t in words])
        self.assertEqual(result["routes"][0][:2], ["answer", 38])
        self.assertEqual(result["routes"][3], result["routes"][4])
        self.assertEqual(len(result["values"]), 12)
        self.assertAlmostEqual(result["values"]["38"][0], .5, delta=.00001)
        self.assertAlmostEqual(result["values"]["40"][1], 0., delta=.001)
