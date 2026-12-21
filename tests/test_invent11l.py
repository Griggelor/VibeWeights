"""Pairwise ranking, open dimensions, private snapshots and revocation."""
from copy import deepcopy
from itertools import combinations
from math import fsum
from random import Random
from sys import float_info
from unittest import TestCase

from vibeweights.invent11l import fit, score


class InventTests(TestCase):
    def test_empty_incomplete_and_exact_prior(self):
        x = {"a": (.875, .125), "b": (.25, .75)}
        for history in ([], [({}, {})], [(x, {})], [({"new": x["a"]}, {"new": 0.})],
                        [(x, {"a": .875, "b": .25})]):
            self.assertEqual(fit(history, 2), (1., 0.))
        # A common offset affects absolute error, but preserves the ordering.
        self.assertEqual(fit([(x, {"a": 1., "b": .375})], 2), (1., 0.))

    def test_one_pair_can_reverse_an_ordering(self):
        x = {"old": (1., 0.), "new": (0., 1.)}
        y = {"new": 1., "old": 0.}
        rule = fit([(x, y)], 2)
        self.assertAlmostEqual(rule[0], 1/3)
        self.assertAlmostEqual(rule[1], 2/3)
        self.assertLess(score(rule, x["old"]), score(rule, x["new"]))
        self.assertEqual(score((1., -.5), (0., 1.)), -.5)
        self.assertEqual(score((1., 1.), (1., 1.)), 2.)

    def test_only_within_round_pairs_and_direction_independence(self):
        x = {"a": (1.,), "b": (0.,), "c": (0.,)}
        y = {"a": 0., "b": 1., "c": 1.}
        # Two informative pairs, one zero difference and no cross-round pairs.
        rows = [(x, y), ({"a": (1.,)}, {"a": 1.})]
        self.assertAlmostEqual(fit(rows, 1)[0], -1/3)
        rows[0] = dict(reversed(list(x.items()))), y
        self.assertAlmostEqual(fit(rows, 1)[0], -1/3)

    def test_withdrawal_does_not_change_older_rules_or_other_heads(self):
        x = {"a": (1., 0.), "b": (0., 1.)}
        y = {"a": 0., "b": 1.}
        history = [(x, y)]
        before = deepcopy(history)
        first = fit(history, 2)
        self.assertEqual(history, before)
        history.append((x, {"a": 1., "b": 0.}))
        second = fit(history, 2)
        self.assertNotEqual(first, second)
        history[1] = x, {}
        self.assertEqual(first, fit(history, 2))
        self.assertEqual(fit([], 2), (1., 0.))
        with self.assertRaises(TypeError):
            second[1] = 0.

    def test_large_menu_long_history_and_new_features(self):
        x = {str(i): (i % 2,) for i in range(1024)}
        y = {k: 1-v[0] for k, v in x.items()}
        pairs = 512**2
        self.assertAlmostEqual(fit([(x, y)], 1)[0], (1-pairs)/(1+pairs))
        z = {"u": (0.,)*65, "v": (0.,)*64+(1.,)}
        rule = fit([(z, {"u": 0., "v": 1.})]*67, 65)
        self.assertEqual(rule[:-1], (1.,)+(0.,)*63)
        self.assertAlmostEqual(rule[-1], 67/68)

    def test_stationarity_against_explicit_differences(self):
        rng = Random(21)
        for dim in (1, 3, 8):
            rows, pairs = [], []
            for n in range(1, 10):
                x = {str(i): tuple(rng.random() for _ in range(dim)) for i in range(n)}
                y = {name: rng.random() for name in x}
                rows.append((x, y))
                for a, b in combinations(x, 2):
                    delta = tuple(u-v for u, v in zip(x[a], x[b], strict=True))
                    pairs.append((delta, y[a]-y[b]))
            w = fit(rows, dim)
            for i in range(dim):
                residual = fsum(d[i]*(fsum(u*v for u, v in zip(d, w, strict=True))-dy)
                                for d, dy in pairs)
                self.assertAlmostEqual(residual+w[i], int(i == 0), places=11)

    def test_invalid_records_and_scores(self):
        x = {"a": (1.,), "b": (.5,)}
        for dim in (0, -1, True, 2.5):
            with self.assertRaises(ValueError):
                fit([], dim)
        for rows in (None, {}, (), [1], [(None, {})], [(x, None)], [(x, {"a": .1})],
                     [(x, {"a": .5, "c": .1})], [({" ": (0.,)}, {})],
                     [({"a": (.1, .2)}, {})], [({"a": [.1]}, {})]):
            with self.assertRaises(ValueError):
                fit(rows, 1)
        for bad in (None, True, float("nan"), float("inf"), -.1, 1.1, 10**400):
            with self.assertRaises(ValueError):
                fit([(x, {"a": .2, "b": bad})], 1)
            with self.assertRaises(ValueError):
                score((1.,), (bad,))
        for weights in ((), None, [1.], (1., .2), (True,), (float("nan"),),
                        (float("inf"),), (10**400,)):
            with self.assertRaises(ValueError):
                score(weights, (1.,))
        with self.assertRaises(ValueError):
            score((float_info.max,)*2, (1., 1.))
