import unittest

import numpy as np

from vibeweights.expert11bn import Specialist
from vibeweights.population11bn import Population
from vibeweights.reserve11bp import select_reserve, winning_gate
from vibeweights.sensor11bm import Sensor, assimilate, unpack


class Selection(unittest.TestCase):
    def setUp(self):
        w = np.zeros((480, 80))
        w[1, 0] = 1
        out = np.zeros((80, 10))
        out[0, 0] = 1
        base = unpack(assimilate((w, np.zeros(80), out, np.zeros(10))))
        self.parent = Population(base)
        gate = np.zeros(481, dtype=np.float32)
        gate[0] = 1
        self.parent.add(Specialist(base, Sensor(base.weights), gate))
        self.x = np.zeros((10, 480))
        self.x[:, 0] = [2, -1, 0, 1, 1, 1, 3, 5, 2, 1]
        self.x[:, 1] = [4, 0, 2, 1, 1, 1, 3, 5, 2, 1]
        self.x[:, 2] = np.arange(10)
        self.x.flags.writeable = False

    def choose(self, mode, seed=3):
        return select_reserve(self.parent, self.x, mode=mode, seed=seed, sizes=(5, 5))

    def test_base_floor_confidence_then_tie(self):
        before = self.parent.encode()
        np.testing.assert_array_equal(winning_gate(self.parent, self.x),
                                      [2, 0, 0, 1, 1, 1, 3, 5, 2, 1])
        np.testing.assert_array_equal(self.choose("targeted"), self.x[[2, 5]])
        np.testing.assert_array_equal(self.choose("targeted", 19), self.x[[2, 5]])
        self.assertEqual(self.parent.encode(), before)

    def test_strata_and_storage(self):
        x = np.zeros((450, 480))
        x[:, 2] = np.arange(450)
        for mode in ("full", "random", "targeted"):
            y = select_reserve(self.parent, x, mode=mode, seed=5)
            self.assertFalse(np.shares_memory(x, y))
            self.assertTrue(y.flags.c_contiguous)
            self.assertEqual(y.nbytes, 1728000 if mode == "full" else 345600)
            self.assertEqual(len(set(y[:, 2])), len(y))
            np.testing.assert_array_equal(np.histogram(y[:, 2], [0, 250, 350, 450])[0],
                                          [250, 100, 100] if mode == "full" else [50, 20, 20])
        np.testing.assert_array_equal(self.choose("random"), self.choose("random"))
        self.assertFalse(np.array_equal(self.choose("random"), self.choose("random", 23)))

    def test_bad_material(self):
        for x, sizes in [(self.x, (5,)), (self.x, (0, 10)), (self.x, (3, 7)),
                         (self.x[:, :479], (10,)), (self.x.astype("f"), (10,)),
                         (self.x * np.nan, (10,))]:
            with self.assertRaises(ValueError):
                select_reserve(self.parent, x, mode="full", seed=1, sizes=sizes)
        with self.assertRaises(ValueError):
            self.choose("other")

    def test_blind_spot_and_full_calibration(self):
        from vibeweights.protect11bo import protect
        from vibeweights.capsule11bo import export_head
        base = self.parent.base
        source = Population(base)
        gate = np.zeros(481, dtype=np.float32)
        gate[2] = 1
        gate[-1] = -7
        model = Sensor((*base.weights[:3], np.eye(10, dtype=np.float32)[4]))
        key = source.add(Specialist(base, model, gate))
        capsule = export_head(source, key)
        partial, _, n, _ = protect(self.parent, capsule, self.choose("targeted"))
        self.assertEqual(n, 0)
        full, _, m, _ = protect(self.parent, capsule, self.x)
        self.assertEqual(m, 1)
        self.assertEqual(partial.predict(self.x)[0][-1].argmax(), 4)
        self.assertEqual(full.predict(self.x)[0][-1].argmax(), 0)


class Compression(unittest.TestCase):
    def test_signed_rounding_scales_and_damage(self):
        from vibeweights.reserve11bp import pack_reserve, unpack_reserve
        x = np.zeros((3, 480))
        x[0, :5] = [127, -127, .5, 1.5, -2.5]
        x[2, :2] = [-254, 5]
        blob = pack_reserve(x)
        self.assertEqual(len(blob), 3 * 484)
        np.testing.assert_array_equal(np.frombuffer(blob, "<f4", count=3), [1, 1, 2])
        x[0, 2:5] = [0, 2, -2]
        x[2, 1] = 4
        np.testing.assert_array_equal(unpack_reserve(blob, 3), x)
        for bad in [blob[:-1], blob + b"0", bytes(4) + blob[4:], blob[:-1] + b"\x80"]:
            with self.assertRaises(ValueError):
                unpack_reserve(bad, 3)
        for value in (np.nan, 1e-80, 1e80):
            with self.assertRaises(ValueError):
                pack_reserve(np.full((1, 480), value))


class Attribution(unittest.TestCase):
    def test_admission_is_not_ownership(self):
        from pathlib import Path
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
        try:
            from reserve11bp import breakdown
        finally:
            sys.path.pop(0)
        order = np.array([700, 500, 699, 499, 299, 300])
        before = np.ones(6, bool)
        after = np.zeros(6, bool)
        was_base = np.array([False, True, True, False, False, True])
        counts = breakdown(before, after, order, [True, False, True], was_base)
        self.assertEqual(counts["prior"]["lost"], 4)
        self.assertEqual(counts["with_head"]["lost"], 2)
        self.assertEqual(counts["with_head"]["lost_from_base"], 1)
        self.assertEqual(counts["without_head"]["lost_from_base"], 2)
        self.assertEqual(counts["old"]["lost"], 1)
        self.assertEqual(counts["third"]["lost"], 1)
