from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import lineage11bq as lab
from diagnose11bq import known_map
from vibeweights.capsule11bo import export_head, import_head
from vibeweights.expert11bn import Specialist
from vibeweights.lineage11bq import align, correspondence, reorder
from vibeweights.population11bn import Population
from vibeweights.sensor11bm import Sensor, assimilate, unpack


class Lineage(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(907)
        base = unpack(assimilate((rng.normal(0, .03, (480, 80)), np.zeros(80),
                                  rng.normal(0, .04, (80, 10)), np.zeros(10))))
        self.receiver = Population(base)
        self.anchors = rng.normal(size=(48, 480))
        self.test = rng.normal(size=(24, 480))
        # Deliberately encode the inverse order without the helper under test.
        a, b, w, d = base.weights
        source = Sensor((-a[:, ::-1], -b[::-1], -w[::-1], d))
        trained = Sensor((*source.weights[:2], -np.eye(80, 10, dtype=np.float32)[::-1],
                          np.eye(10, dtype=np.float32)[4]))
        gate = np.zeros(481, dtype=np.float32)
        gate[-1] = 1
        self.head = Specialist(source, trained, gate)

    def test_signed_map_restores_scores_on_unseen_data_but_direct_import_fails(self):
        sender = Population(self.head.base)
        key = sender.add(self.head)
        root = self.receiver.encode()
        with self.assertRaisesRegex(ValueError, "different base"):
            import_head(self.receiver, export_head(sender, key))
        aligned, m = lab.adapt_record(self.receiver.base, sender.encode(), self.anchors, "matched")
        np.testing.assert_array_equal(m, -np.eye(80)[::-1])
        self.receiver.add(aligned)
        scores = Population.decode(self.receiver.encode()).predict(self.test)[0]
        np.testing.assert_allclose(scores, sender.predict(self.test)[0], atol=1e-6)
        swapped, _ = align(self.receiver.base, self.head, self.anchors, "swapped")
        self.assertGreater(np.max(np.abs(scores - swapped.scores(self.test))), .01)
        self.receiver.forget(self.receiver.keys[0])
        self.assertEqual(root, self.receiver.encode())

    def test_anchor_order_and_input_checks(self):
        for method in ("matched", "ridge"):
            original, _ = align(self.receiver.base, self.head, self.anchors, method)
            reverse, _ = align(self.receiver.base, self.head, self.anchors[::-1], method)
            np.testing.assert_allclose(original.scores(self.test), reverse.scores(self.test), atol=1e-6)
        for invalid in (self.anchors[:47], np.zeros_like(self.anchors),
                        np.full_like(self.anchors, np.nan)):
            with self.assertRaises(ValueError):
                align(self.receiver.base, self.head, invalid, "matched")
        with self.assertRaises(ValueError):
            correspondence(np.zeros((48, 80)), np.zeros((48, 80)))
        with self.assertRaises(ValueError):
            reorder(self.receiver.base, np.zeros(80, dtype=int), np.ones(80))

    def test_real_drift_and_symmetry(self):
        base = self.receiver.base
        changed, distance = lab.drift(base, (self.anchors.repeat(2, 0), np.arange(96) % 10), 6, 9)
        self.assertGreater(distance, 0)
        self.assertFalse(np.array_equal(base.weights[0], changed.weights[0]))
        other = reorder(changed, np.roll(np.arange(80), 7), np.tile([1, -1], 40))
        np.testing.assert_allclose(changed.scores(self.test), other.scores(self.test), atol=1e-6)

    def test_known_order_oracle_independent_of_anchors(self):
        seed = 620
        rng = np.random.default_rng(seed + 300)
        p, signs = rng.permutation(80), rng.choice([-1, 1], 80)
        sender = Population(reorder(self.head.base, p, signs))
        trained = reorder(self.head.expert, p, signs)
        sender.add(Specialist(sender.base, Sensor((*sender.base.weights[:2], *trained.weights[2:])),
                              self.head.gate))
        restored = known_map(seed, self.head.base, sender)
        np.testing.assert_allclose(restored.scores(self.test), self.head.scores(self.test), atol=1e-6)
        wrong = known_map(seed + 1, self.head.base, sender)
        self.assertGreater(np.max(np.abs(wrong.scores(self.test) - self.head.scores(self.test))), .01)

    def test_one_failed_distance_blocks_overall_pass(self):
        rows = []
        for d in lab.DISTANCES:
            for old in lab.SPLITS:
                arms = {a: dict(counts={p: dict(correct=int(p == "third" and a == "matched"),
                                                 gained=0, lost=0, active=0) for p in lab.PARTS})
                        for a in lab.ARMS}
                rows.append(dict(steps=d, old=old, arms=arms, recovered=80,
                                 cpu_us=dict(matched=1, local200=2)))
        self.assertTrue(lab.summarize(rows)["passed"])
        rows[-1]["arms"]["matched"]["counts"]["old"]["lost"] = 16
        rows[-1]["arms"]["local200"]["counts"]["old"]["lost"] = 16
        self.assertFalse(lab.summarize(rows)["passed"])
        with self.assertRaises(ValueError):
            lab.summarize(rows[:-1])
