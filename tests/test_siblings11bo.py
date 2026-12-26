from itertools import combinations
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import siblings11bo as lab
from vibeweights.population11bn import Population
from vibeweights.sensor11bm import assimilate, unpack


class Siblings(unittest.TestCase):
    def test_training_roles_and_no_held_out_recordings(self):
        # Encode identities, including recording numbers, in every feature.
        x = np.broadcast_to(np.arange(3000).reshape(6, 10, 50, 1), (6, 10, 50, 480))
        root = Population(unpack(assimilate((np.zeros((480, 80)), np.zeros(80),
                                             np.zeros((80, 10)), np.eye(10)[0])))).encode()
        branches = []

        def founder(training, seed, rng):
            self.assertEqual(len(training[0]), 900)
            ids = training[0][:, 0]
            self.assertTrue(((ids < 1500) & (ids % 50 < 30)).all())
            return root

        def learn(base, eyes, reserve, lessons):
            self.assertEqual(base, root)
            ids = reserve[:, 0]
            self.assertTrue(((ids < 1500) & (ids % 50 >= 30) & (ids % 50 < 40)).all())
            roles = []
            for audio, labels, images in lessons:
                self.assertFalse(audio.flags.writeable)
                self.assertFalse(images.flags.writeable)
                ids = audio[:, 0]
                self.assertTrue(((ids >= 1500) & (ids % 50 < 30)).all())
                roles.append(set(ids))
            branches.append(roles)
            return [((), False, root) for _ in roles]

        def pairs(data, bank, seed):
            return (*data, np.zeros((300, 196)))

        with patch.object(lab, "founder", founder), patch.object(lab, "learn", learn), \
                patch.object(lab.bn, "observations", pairs):
            row, receiver, joined, _, key, _ = lab.train_line(x, None, None, (0, 1, 2), 27780)
        self.assertEqual(list(map(len, branches)), [2, 1, 3])
        self.assertEqual(branches[0]+branches[1], branches[2])
        self.assertEqual(len(set.union(*branches[2])), 900)
        self.assertIsNone(key)
        self.assertEqual(receiver.encode(), joined.encode())
        self.assertEqual(row["admitted"], [False]*3)

    def test_mixed_exam_counts_both_sides_of_each_boundary(self):
        order = np.array([700, 299, 300, 899, 699, 0])
        before = np.array([0, 1, 1, 0, 1, 0], dtype=bool)
        after = np.array([1, 0, 0, 1, 1, 1], dtype=bool)
        self.assertEqual(lab.measure(before, after, order), {
            "old": dict(correct=1, gained=1, lost=1),
            "prior": dict(correct=1, gained=0, lost=1),
            "third": dict(correct=2, gained=2, lost=0)})

    def test_prior_loss_blocks_positive_net_result(self):
        prior = np.array([1, 0, 0], dtype=bool)
        new = np.array([0, 1, 1], dtype=bool)
        order = np.array([300, 700, 701])
        baseline = lab.measure(prior, prior, order)
        rows = [dict(old=old, receiver=baseline, joint=baseline, identical=False,
                     admitted=[True]*3, questions=[1]*3, transfer=lab.measure(prior, new, order))
                for old in combinations(range(6), 3)]
        self.assertFalse(lab.summarize(rows)["passed"])
        with self.assertRaises(ValueError):
            lab.summarize(rows[:-1])
