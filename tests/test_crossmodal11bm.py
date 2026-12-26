import hashlib
from types import SimpleNamespace
import unittest

import numpy as np
from vibeweights import crossmodal11bm as cm
from vibeweights.sensor11bm import Sensor


class CrossmodalTest(unittest.TestCase):
    def setUp(self):
        def binary(gain):
            return Sensor((np.eye(2, dtype="f"), np.zeros(2, "f"),
                           gain*np.eye(2, dtype="f"), np.zeros(2, "f")))
        self.ear = binary(1)
        self.pocket = SimpleNamespace(_sensors={"digits": binary(10), "speech": self.ear})
        self.x = np.tile(np.eye(2, dtype="f"), (5, 1))

    def test_intervention_and_rollback(self):
        expected = self.ear.scores(self.x)
        model, stats = cm.adapt(self.pocket, self.x, self.x)
        self.assertEqual(stats["used"], 10)
        self.assertGreater(model.scores(self.x)[0, 0], expected[0, 0])
        self.assertIs(model.weights[0], self.ear.weights[0])
        np.testing.assert_array_equal(expected, self.ear.scores(self.x))
        half = cm.damped(self.ear, model)
        np.testing.assert_allclose(2*half.weights[2], self.ear.weights[2]+model.weights[2])
        bad, stats = cm.adapt(self.pocket, self.x, self.x[:, ::-1])
        self.assertIs(bad, self.ear)
        self.assertTrue(stats["blocked"])
        broken, _ = cm.adapt(self.pocket, self.x, self.x[:, ::-1], guard=False)
        self.assertEqual(broken.scores(self.x)[0].argmax(), 1)

    def test_guard_threshold_and_no_votes(self):
        images = self.x.copy()
        images[:4] = images[:4, ::-1]
        self.assertFalse(cm.adapt(self.pocket, self.x, images)[1]["blocked"])
        images[4] = images[4, ::-1]
        self.assertTrue(cm.adapt(self.pocket, self.x, images)[1]["blocked"])
        self.assertTrue(cm.adapt(self.pocket, self.x, np.zeros_like(images))[1]["blocked"])
        self.assertTrue(cm.audio_only(self.ear, self.x)[1]["blocked"])

    def test_invalid_supervision_or_pair_count(self):
        with self.assertRaises(ValueError):
            cm.adapt(self.pocket, self.x, self.x[:-1])
        with self.assertRaises(ValueError):
            cm.instructed(self.ear, self.x, np.full(10, -1))
        with self.assertRaises(ValueError):
            cm.encode(self.ear)

    def test_exact_export_and_malformed_record(self):
        rng = np.random.default_rng(42)
        a = rng.integers(-7, 8, (480, 80)).astype("f")
        a[:, 0] = 0
        ear = Sensor((a, np.zeros(80, "f"), rng.normal(size=(80, 10)).astype("f"), np.ones(10, "f")))
        blob = cm.encode(ear)
        self.assertEqual(len(blob), 23116)
        copied = cm.decode(blob)
        for actual, expected in zip(copied.weights, ear.weights):
            np.testing.assert_array_equal(actual, expected)
        body = blob[:4] + b"\xff" + blob[5:-32]
        for invalid in [blob[:-1], blob+b"!", body+hashlib.sha256(body).digest(), body+blob[-32:]]:
            with self.assertRaises(ValueError):
                cm.decode(invalid)
