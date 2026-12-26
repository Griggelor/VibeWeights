"""Interventions and independent counterexamples for the pair gate."""
from itertools import combinations
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

from pairguard11bm import interventions
from vibeweights.pairguard11bm import conflicts, guarded


class PairGuardTests(unittest.TestCase):
    def setUp(self):
        self.idx = np.repeat(np.arange(10), 30)
        self.votes = np.eye(10)[self.idx]

    def test_exact_swaps_and_paired_reordering(self):
        order = np.random.default_rng(42).permutation(300)
        self.assertEqual(conflicts(self.votes, self.votes), [])
        for i,j in combinations(range(10), 2):
            other = self.votes.copy()
            other[:,[i,j]] = other[:,[j,i]]
            self.assertEqual(conflicts(self.votes[order], other[order]),
                             [dict(pair=[i,j], margin=60, reciprocal=True)])

    def test_tie_one_sided_and_below_threshold(self):
        y = self.idx.copy()
        y[:29] = 1
        self.assertEqual(conflicts(self.votes, np.eye(10)[y]), [])
        y[29] = 1
        self.assertEqual(conflicts(self.votes, np.eye(10)[y]),
                         [dict(pair=[0,1], margin=0, reciprocal=False)])
        y[30] = 0
        self.assertEqual(conflicts(self.votes, np.eye(10)[y]),
                         [dict(pair=[0,1], margin=2, reciprocal=False)])

    def test_reject_invalid_votes(self):
        for bad in (self.votes[:-1], self.votes * np.nan, self.votes*2,
                    self.votes.astype(int), np.zeros_like(self.votes)):
            with self.assertRaises(ValueError):
                conflicts(self.votes, bad)

    def test_rejection_precedes_fitting(self):
        def sensor(votes):
            return SimpleNamespace(scores=lambda _: votes)
        ear = sensor(self.votes)
        pocket = SimpleNamespace(_sensors={'speech':ear,'digits':sensor(self.votes[::-1])})
        with patch('vibeweights.pairguard11bm.select', side_effect=AssertionError):
            output, info = guarded(pocket, np.zeros((300,480)), np.zeros((300,196)),
                                   np.zeros((250,480)))
        self.assertIs(output, ear)
        self.assertEqual(info['quarters'], 0)
        self.assertTrue(info['flags'])

    def test_picture_swap_does_not_change_within_digit_index(self):
        rng = np.random.default_rng(912)
        # Unique picture id in two columns. Independent check through paired rows.
        bank = [np.column_stack((np.arange(30), np.full(30,i), np.zeros((30,194)))) for i in range(10)]
        target = (np.arange(300).reshape(-1,1), self.idx)
        runs = interventions(target, bank, rng)
        _, inputs, reference = next(runs)
        order = np.argsort(inputs.ravel())
        base = reference[order].reshape(10,30,196)
        count = 0
        for (i,j), x, images in runs:
            count += 1
            np.testing.assert_array_equal(x, inputs)
            wanted = base.copy()
            wanted[[i,j]] = wanted[[j,i]]
            np.testing.assert_array_equal(images[order], wanted.reshape(-1,196))
        self.assertEqual(count, 45)
