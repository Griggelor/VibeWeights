from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import routing11bt as lab
from vibeweights import routing11bt as rt
from vibeweights.expert11bn import Specialist
from vibeweights.population11bn import Population
from vibeweights.sensor11bm import Sensor, assimilate, unpack


class Routing(unittest.TestCase):
    def setUp(self):
        base = unpack(assimilate((np.zeros((480, 80)), np.zeros(80),
                                  np.zeros((80, 10)), np.eye(10)[0])))
        self.pop = Population(base)
        self.root = self.pop.encode()
        model = Sensor((*base.weights[:3], np.eye(10, dtype=np.float32)[3]))
        self.gate = np.zeros(481, dtype=np.float32)
        self.gate[0] = 1
        self.pop.add(Specialist(base, model, self.gate))
        self.record = self.pop.encode()
        x = np.random.default_rng(411).normal(size=(200, 480))
        x[:, 0] = np.arange(1, 201)
        self.training, self.calibration = x[:160], x[160:]
        self.payload = {mode: rt.fit(mode, self.training, self.calibration, self.gate)
                        for mode in rt.MODES}

    def test_isolated_decision_and_distinct_hypotheses(self):
        x = np.zeros((4, 480))
        x[:, 0] = [-1, 1, 300, 300]
        x[-1, -60:] = 10
        expected = [[0, 0, 0, 0], [0, 3, 3, 3], [0, 0, 3, 3], [0, 3, 3, 0], [0, 3, 3, 0]]
        records = dict(frozen=self.root, bo=self.record)
        for mode, payload in self.payload.items():
            records[mode] = rt.bind(mode, self.record, payload)
            router = rt.Router(self.record, records[mode])
            p, a = router.predict(x)
            rp, ra = router.predict(x[::-1])
            np.testing.assert_array_equal(p, rp[::-1])
            np.testing.assert_array_equal(a, ra[::-1])
        out = lab.restart(records, x)
        np.testing.assert_array_equal(out[:, :, :10].argmax(2), expected)
        np.testing.assert_array_equal(out[:, :, 10], np.asarray(expected) == 3)

    def test_whitening_agrees_with_independent_inverse(self):
        rng = np.random.default_rng(3)
        check = rng.normal(size=(8, 60))
        x = self.training[:, -60:]
        cov = np.cov(x.T)
        inv = np.linalg.inv(cov + .05*np.trace(cov)/60*np.eye(60))
        z = check - x.mean(0)
        expected = np.diag(z @ inv @ z.T)
        model = rt.Router(self.record, rt.bind("full", self.record, self.payload["full"]))
        np.testing.assert_allclose(rt._distance(check, model.params), expected, rtol=.002)
        self.assertAlmostEqual(float(np.frombuffer(self.payload["bias"], "<f4")[0]), 164.9, places=4)

    def test_bad_material_and_binding(self):
        with self.assertRaises(ValueError):
            rt.fit("full", self.training, self.training[:40], self.gate)
        with self.assertRaises(ValueError):
            rt.fit("full", self.training, self.calibration, -self.gate)
        payload = self.payload["full"]
        blob = rt.bind("full", self.record, payload)
        damaged = payload[:-4] + np.array([np.nan], "<f4").tobytes()
        for bad in (blob[:-1], blob+b"x", rt.bind("full", self.root, payload),
                    rt.bind("full", self.record, damaged), rt.bind("full", self.record, payload[2:])):
            with self.assertRaises(ValueError):
                rt.Router(self.record, bad)

    def test_training_calibration_and_unknown_voices_are_disjoint(self):
        # Trace identities through the actual laboratory split, stopping before
        # any model training that could obscure an accidental leak.
        x = np.broadcast_to(np.arange(3000).reshape(6, 10, 50, 1), (6, 10, 50, 480))
        seen = []

        def inspect(mode, training, calibration, gate):
            ids = training[:, 0]
            check = calibration[:, 0]
            self.assertTrue(np.all(ids % 50 < 16))
            self.assertTrue(np.all((check % 50 >= 16) & (check % 50 < 20)))
            self.assertEqual(len(set(ids) | set(check)), 200)
            self.assertEqual(len(set(ids // 500) | set(check // 500)), 1)
            self.assertGreaterEqual(ids.min(), 1500)
            seen.append(mode)
            return b""

        with patch.object(lab.lab, "founder", return_value=self.root), \
                patch.object(lab.lab, "boundary", return_value=self.gate), \
                patch.object(lab.lab, "reserve_threshold", return_value=0.), \
                patch.object(rt, "fit", inspect), patch.object(lab, "STEPS", ()):
            lab.line(x, (0, 1, 2), 27780, None)
        self.assertEqual(seen, list(rt.MODES))

    def test_strict_limits_and_bias_tie(self):
        totals = {a: dict(old=dict(lost=15), prior=dict(lost=40), third=dict(gained=85, lost=5))
                  for a in lab.ARMS}
        totals["bo"]["third"]["gained"] = 105
        self.assertTrue(lab.criteria(totals)["passed"]["full"])
        self.assertFalse(lab.criteria(totals)["better_than_bias"])
        totals["bias"]["prior"]["lost"] = 41
        self.assertTrue(lab.criteria(totals)["better_than_bias"])
        for part, key in (("third", "lost"), ("old", "lost"), ("prior", "lost")):
            totals["full"][part][key] += 1
            self.assertFalse(lab.criteria(totals)["passed"]["full"])
            totals["full"][part][key] -= 1
        with self.assertRaises(ValueError):
            lab.summarize([])
