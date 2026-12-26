import hashlib
import unittest
from types import SimpleNamespace

import numpy as np
from vibeweights.sensor11bm import assimilate, from_life, unpack


class SensorTransfer(unittest.TestCase):
    def setUp(self):
        self.w = [np.array([[2., 0., -3.], [-2., 0., 0.], [0., 0., 3.]]),
                  np.array([0., .5, 0.]),
                  np.array([[1., 0.], [0., 1.], [-1., 0.]]),
                  np.array([0., -.5])]

    def test_exact_alphabets_padding_and_fresh_input(self):
        x = np.array([[.5, 0., .5], [0., 1., 0.]])
        odds = np.exp([np.tanh(1.), -np.tanh(2.)]) / np.exp(np.tanh(.5)-.5)
        for bits in (2, 4, 8):
            blob = assimilate(self.w, bits)
            width = 8 // bits
            self.assertEqual(len(blob), 43 + 8*5 + sum((n+width-1)//width for n in (9, 6)))
            p = unpack(blob).scores(x)
            np.testing.assert_allclose(p[:, 0], odds/(1+odds), atol=1e-6)
            np.testing.assert_allclose(p.sum(1), 1, atol=1e-6)

    def test_optimization_and_determinism(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            w = [rng.normal(size=s) for s in ((55, 17), 17, (17, 7), 7)]
            compact = assimilate(w)
            self.assertEqual(compact, assimilate([np.asfortranarray(v) for v in w]))
            baseline = assimilate(w, optimize=False)
            def error(blob):
                return sum(np.sum((a-b)**2) for a,b in zip(w, unpack(blob).weights))
            self.assertLess(error(compact), error(baseline))

    def test_selection_and_independence(self):
        live = SimpleNamespace(w=self.w)
        retained = SimpleNamespace(w=[-w for w in self.w])
        hand = SimpleNamespace(net=live, old=retained, loss=[2., 1.])
        life = SimpleNamespace(work=SimpleNamespace(hand=hand), ear=live)
        bundle = from_life(life)
        self.assertEqual(bundle["digits"], assimilate(retained.w))
        hand.loss[0] = 1.
        self.assertEqual(from_life(life)["digits"], bundle["speech"])
        hand.old = None
        self.assertEqual(from_life(life)["digits"], bundle["speech"])
        self.w[0].fill(0)
        self.assertNotEqual(assimilate(self.w), bundle["speech"])
        self.assertGreater(unpack(bundle["speech"]).weights[0][0, 0], 1.)

    def test_integrity_and_structure(self):
        blob = assimilate(self.w)
        for invalid in [blob[:-1], blob+b"!", blob[1:], blob[:-2]+b"xx", b""]:
            with self.assertRaises(ValueError):
                unpack(invalid)
        # Re-seal invalid metadata, a reserved code and nonzero padding.
        for offset, value in [(0, 0), (4, 3), (5, 0), (35, 255), (39, 240)]:
            body = bytearray(blob[:-32])
            body[offset] = value
            with self.assertRaises(ValueError):
                unpack(bytes(body)+hashlib.sha256(body).digest())

    def test_reject_bad_inputs(self):
        for bits in (1, 3, 4., True):
            with self.assertRaises(ValueError):
                assimilate(self.w, bits)
        for bias in [np.ones(2), np.full(3, np.nan), np.ones(3, complex)]:
            with self.assertRaises(ValueError):
                assimilate([self.w[0], bias, *self.w[2:]])
        for x in [np.zeros((2, 2)), np.ones(3), np.full((2, 3), np.inf)]:
            with self.assertRaises(ValueError):
                unpack(assimilate(self.w)).scores(x)
