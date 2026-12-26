"""Reproduce the ordering artefact and test two independent message channels."""
import unittest

import numpy as np

import study11bh2 as bh
from vibeweights.society11bh2 import Population, advance, communicate, relay


class SocietyTest(unittest.TestCase):
    def test_permutation_does_not_follow_sorted_targets(self):
        labels = np.array([s for _, s, _ in bh.slips("exam")])
        self.assertEqual((np.roll(labels, 1) == labels).sum(), 60)
        # Encode the row index into every sender to recover the actual route.
        x = np.broadcast_to(np.arange(72)[None, :, None], (3, 72, 50)).copy()
        pooled, _ = relay(x, np.zeros(3), np.zeros(3), "shuffle")
        received = (2*pooled[0, :, 0]-x[0, :, 0]).astype(int)
        np.testing.assert_array_equal(np.sort(received), np.arange(72))
        self.assertFalse((received == np.arange(72)).any())
        self.assertLess((labels[received] == labels).sum(), 36)

    def setUp(self):
        rng = np.random.default_rng(1086)
        self.x = rng.normal(size=(16, 50))
        self.calibration = rng.normal(size=(24, 50)), rng.integers(38, 50, size=24)
        self.population = Population(rng.normal(size=(3, 2, 50, 50)), np.full(3, .5), np.zeros(3))

    def test_partition_keeps_opposite_requests_together(self):
        seen = set()
        for part, size in (("private", 96), ("calibration", 24), ("lesson", 48), ("exam", 72)):
            slips = list(bh.slips(part))
            self.assertEqual(len(set(t for t, _, _ in slips)), size)
            pairs = {tuple(sorted((a, b))) for _, a, b in slips}
            self.assertFalse(seen.intersection(pairs))
            seen.update(pairs)
        self.assertEqual(len(seen), 66)

    def test_private_and_internal_switches_block_the_right_senders(self):
        pop = self.population
        w = pop.weights.copy()
        w[1:] *= -5
        w[:, 1] *= -4
        changed = Population(w, pop.preference, pop.reliability)
        self.assertFalse(np.array_equal(communicate(pop, self.x, "11")[0][0],
                                        communicate(changed, self.x, "11")[0][0]))
        a = advance(pop, self.calibration, self.x, "00")
        b = advance(changed, self.calibration, self.x, "00")
        np.testing.assert_array_equal(a[0].weights[0, 0], b[0].weights[0, 0])
        self.assertFalse(a[2].any())
        self.assertTrue((a[1] == np.arange(3)[:, None]).all())
        peer_only = communicate(pop, self.x, "01")
        self.assertFalse(peer_only[2].any())
        self.assertFalse((peer_only[1] == np.arange(3)[:, None]).any())
        internal_only = communicate(pop, self.x, "10")
        self.assertTrue(internal_only[2].any())
        self.assertTrue((internal_only[1] == np.arange(3)[:, None]).all())

    def test_switch_and_restore(self):
        pop = self.population
        pop.weights.setflags(write=False)
        start = communicate(pop, self.x, "11")
        replacement = communicate(pop, self.x, "replace")
        self.assertFalse((start[1] == replacement[1]).any())
        self.assertFalse(np.array_equal(start[0], replacement[0]))
        np.testing.assert_array_equal(start[0], communicate(pop, self.x, "11")[0])
        descendant = advance(pop, self.calibration, self.x, "11")[0]
        self.assertFalse(np.shares_memory(descendant.weights, pop.weights))
        self.assertFalse(np.array_equal(descendant.weights, pop.weights))
        with self.assertRaises(ValueError):
            communicate(pop, self.x, "unverified")

    def test_shape_and_invalid_slot(self):
        with self.assertRaises(ValueError):
            advance(self.population, self.calibration, self.x[:-1], "11")
        self.calibration[1][0] = 51
        with self.assertRaises(ValueError):
            advance(self.population, self.calibration, self.x, "10")

    def test_full_path(self):
        r = bh.run()
        self.assertEqual(r["isolated_matches"], 8*3*72)
        a = r["report"]
        self.assertTrue(a["restored"])
        self.assertTrue(all(sum(row) == 8*3*16 for row in a["sources"]))
        self.assertTrue(all(0 < n < 8*3*16 for n in a["internal"]))
        self.assertEqual(a["switched_solo"][0], a["solo"][3][1])
        self.assertEqual(a["changed"][3], 0)
        self.assertGreater(a["changed"][1], 0)
        self.assertGreater(a["changed"][2], 0)
        self.assertFalse(r["adopted"])


if __name__ == "__main__":
    unittest.main()
