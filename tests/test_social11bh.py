"""Interventions on real BB headings and explicit adversarial head proposals."""
import hashlib
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import study11bh as bh
from vibeweights.social11bh import competition, predict


class SocialTest(unittest.TestCase):
    def setUp(self):
        self.x = np.eye(50)[0]
        self.a = np.zeros((50, 50))
        self.b = self.a.copy()

    def test_tie_parent_and_ablation(self):
        self.b[1, 0] = 12.
        x = self.x[None]
        self.assertEqual(predict(x, (self.a, self.b), True).argmax(), 0)
        self.b[1, 0] += .5
        self.assertEqual(predict(x, (self.a, self.b), True).argmax(), 1)
        self.assertEqual(predict(x, (self.a, self.b), False).argmax(), 0)
        self.assertEqual(predict(x, (self.a, self.b), True).argmax(), 1)

    def test_nonfinite_masked_proposal(self):
        self.b[2, 0] = np.nan
        with self.assertRaisesRegex(ValueError, "nonfinite"):
            competition(self.x[None], (self.a, self.b), False)

    def test_no_probation_after_32_updates(self):
        state = bh.State("fixed", self.a, self.b, 95)
        self.assertEqual(bh.update(state, self.x, 3, np.zeros_like(self.a)), 1)
        np.testing.assert_array_equal(state.a, np.zeros_like(self.a))
        last = state.b.copy()
        self.assertEqual(bh.update(state, self.x, 3), 0)
        np.testing.assert_array_equal(state.b, last)
        self.assertGreater(state.a[3, 0], 0.)

    def test_link_must_change_an_action(self):
        self.a[2, 0] = 1.
        self.b[1, 2] = 50.
        link = bh.State("link", self.a, self.b, 128)
        self.assertEqual(predict(self.x[None], link.active(), True).argmax(), 1)
        self.assertEqual(predict(self.x[None], (self.a, self.b), True).argmax(), 0)
        self.assertEqual(predict(self.x[None], (self.a, self.b), False).argmax(), 0)

    def test_corrupted_resume_and_learning_state(self):
        state = bh.State("link", self.a, self.b, 95)
        blob = state.store()
        token = hashlib.sha256(blob).hexdigest()
        with self.assertRaisesRegex(ValueError, "revision"):
            bh.restore(blob + b" ", token)
        with self.assertRaisesRegex(ValueError, "probation"):
            bh.update(bh.restore(blob, token), self.x, 3)
        modified = bh.State("link", self.a, self.b, 13).store()
        with self.assertRaisesRegex(ValueError, "invalid state"):
            bh.restore(modified, hashlib.sha256(modified).hexdigest())

    def test_private_birth_and_norm(self):
        parents = ((np.eye(50), np.eye(50)), (np.eye(50), -np.eye(50)))
        for arm in bh.CONTROLS + bh.CANDIDATES:
            state = bh.birth(arm, parents, 12)
            if arm == "mutation":
                self.assertAlmostEqual(np.linalg.norm(state.b + np.eye(50)), .15*np.sqrt(50))
            if arm == "random":
                self.assertAlmostEqual(np.linalg.norm(state.b), np.sqrt(50))
            if arm == "cross":
                self.assertEqual(np.count_nonzero(state.b.diagonal() > 0), 25)
            state.a.fill(2)
            state.b.fill(3)
            np.testing.assert_array_equal(parents[0][1], np.eye(50))
            np.testing.assert_array_equal(parents[1][1], -np.eye(50))

    def test_rare_skill_destructive_intervention(self):
        base = bh.load(bh.BA, bh.BB)
        rows = [r for r in bh.cards(base, 13101, 4) if r.slot == 38]
        self.assertEqual(len(rows), 8)
        row = rows[0]
        x = np.array(bh.observe(*base, row.request()[0]))
        self.a[39] = 40*x
        self.b[38] = 100*x
        full, cut, restored = bh._restart([row], [(self.a, self.b), (self.a,), (self.a, self.b)])
        self.assertEqual(full[0][:2], [1, 38])
        self.assertLess(abs(full[0][2] - bh.references([row])[0]), .03)
        self.assertEqual(cut[0][:2], [0, 39])
        self.assertEqual(full, restored)

    def test_test_texts_and_positions_separate(self):
        base = bh.load(bh.BA, bh.BB)
        for seed in bh.SEEDS:
            early = [r for phase in range(4) for r in bh.cards(base, seed, phase)]
            test = bh.cards(base, seed, 4)
            self.assertTrue(set(r.request()[0] for r in early).isdisjoint(r.request()[0] for r in test))
            self.assertEqual(len(set(r.args for r in early+test)), 224)
            self.assertEqual(sum(r.slot == 38 for r in early), 3)
