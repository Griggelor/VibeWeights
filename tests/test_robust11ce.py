from unittest import TestCase

import numpy as np
import robust11ce as ce
from separate11bz import world


class Robustness(TestCase):
    def test_blind_reserve_and_balanced_anchors(self):
        for seed in ce.SEEDS:
            facts, held, seen, _ = world(seed)
            anchors, reserve, test = ce.divide(facts, seed)
            np.testing.assert_array_equal(np.bincount(facts[anchors]), [3]*4)
            self.assertEqual((len(anchors),len(reserve),len(test)), (12,60,24))
            np.testing.assert_array_equal(np.sort(np.r_[anchors,reserve,test]), np.arange(96))
            # Reconstruct the sampling step using only occupied indices after anchor choice.
            rng = np.random.default_rng(seed+400000)
            for _ in range(4):
                rng.choice(24, 3, replace=False)
            pool = rng.permutation(np.setdiff1d(np.arange(96), anchors))
            np.testing.assert_array_equal(pool, np.r_[reserve,test])

    def test_orthogonal_encoding_and_same_anonymous_answers(self):
        seed = 61804
        facts, held, seen, _ = world(seed)
        raw = ce.cases(seed, facts, seen, held, False)
        mixed = ce.cases(seed, facts, seen, held, True)
        for (x,y), (u,v) in zip(raw, mixed, strict=True):
            np.testing.assert_array_equal(y,v)
            np.testing.assert_allclose(x[:48] @ x[:48].T, u[:48] @ u[:48].T, atol=1e-12)
            self.assertTrue(np.all(np.count_nonzero(u, axis=1) == x.shape[1]))
        self.assertEqual(raw[-1][0].shape, (64,108))
        self.assertTrue(np.all(raw[-1][0][:,:96] == 0))
        self.assertEqual(len(set(map(bytes, mixed[2][0])) & set(map(bytes,mixed[1][0]))), 0)

    def test_rotation_ceiling_and_swap_denominators_on_skewed_data(self):
        counts = [2,3,7,12]
        facts = np.repeat(np.arange(4),counts)
        self.assertEqual((len(ce.OTHER),len(ce.SWAPS)), (20,6))
        for key in ce.OTHER:
            expected = np.array(list(map(int,key)))[facts]
            correct = max(np.sum(expected == (facts+r)%4) for r in range(4))
            self.assertEqual(ce.rotation(counts, key), 16*correct)
        changed = sum((np.array(list(map(int,p)))[facts]!=facts).sum() for p in ce.SWAPS)
        self.assertEqual(changed, 3*len(facts))
