from unittest import TestCase
import numpy as np
import separate11bz as bz
import subspace11ca as ca
import permutations11cc as cc
from vibeweights.subspace11ca import identify, mapping, edit


class CausalTest(TestCase):
    def test_holdout_and_pairs_survive_shuffle(self):
        rng = np.random.default_rng(108)
        facts, held, _, _ = bz.world(31800)
        for fn, n in [(ca.split,48), (cc.split,12)]:
            cal, test = fn(facts, held, rng)
            np.testing.assert_array_equal(np.sort(np.r_[cal, test]), np.arange(96))
            self.assertEqual(len(cal), n)
            source = facts[rng.permutation(cal)]
            for perm in cc.ALL:
                ids = ca.partners(source, perm)
                np.testing.assert_array_equal(np.sort(ids), np.arange(n))
                np.testing.assert_array_equal(source[ids], np.array(perm)[source])
            with self.assertRaises(ValueError):
                ca.partners(source[:-1], np.arange(4))
        self.assertEqual(sum(cc.oracle(p)==4 for p in cc.ALL), 4)
        self.assertEqual(cc.oracle((1,0,2,3)), 2)
        for p in cc.ALL:
            rotated = max(sum((i+j)%4==v for i,v in enumerate(p)) for j in range(4))
            self.assertEqual(cc.oracle(p), rotated)

    def test_protected_activation_changes_in_a_nonorthogonal_basis(self):
        objects = np.array([[2., 1., 1.], [4., 1., 1.]])
        nuisance = np.array([[1., 1., 0.], [0., 0., 1.]])
        frame = identify(objects, nuisance, rank=1)
        np.testing.assert_allclose(nuisance @ frame.read, 0., atol=1e-13)
        np.testing.assert_allclose(frame.write.T @ frame.read, np.eye(1))
        weights = (np.eye(3), np.zeros(3), np.eye(3), np.ones(3))
        change = mapping(frame, objects, objects[::-1])
        np.testing.assert_allclose(change, [[-1.]])
        for shift in (0., 1., -2.):
            x = objects + shift*nuisance
            for transform, target in [(change, objects[::-1]), (None, objects.mean(0))]:
                a, b, w, d = edit(weights, frame, transform)
                np.testing.assert_allclose(x @ a + b, target+shift*nuisance, atol=1e-13)
                np.testing.assert_array_equal(w, weights[2])
                np.testing.assert_array_equal(d, weights[3])
        np.testing.assert_array_equal(weights[0], np.eye(3))
        # Orthogonal removal has the expected collateral effect.
        plain = identify(objects, nuisance, rank=1, protect=False)
        self.assertGreater(np.linalg.norm(nuisance @ plain.read), .9)

    def test_refuse_degenerate_calibration(self):
        with self.assertRaises(ValueError):
            identify(np.ones((8, 4)), np.eye(4))
        with self.assertRaises(ValueError):
            identify(np.eye(4), np.eye(4))
        frame = identify(np.eye(4), np.ones((1,4)))
        for invalid in [np.ones((2,4)), np.eye(4)*np.nan]:
            with self.assertRaises(ValueError):
                mapping(frame, invalid, invalid)
        with self.assertRaises(ValueError):
            mapping(frame, np.eye(4), np.ones((2,4)))

    def test_different_orderings_change_only_assignment(self):
        rng = np.random.default_rng(9)
        objects = np.eye(4, 6)[np.arange(12)%4]
        f = identify(objects, np.eye(6)[4:])
        target = np.array([1,0,2,3])
        ids = rng.permutation(12)
        for rows in [np.arange(12), ids]:
            x = objects[rows]
            y = x[ca.partners(rows%4, target)]
            transform = mapping(f, x, y)
            w = (np.eye(6), np.zeros(6), np.eye(6), np.zeros(6))
            a, b, _, _ = edit(w, f, transform)
            np.testing.assert_allclose(objects[:4] @ a + b, objects[target], atol=1e-13)
