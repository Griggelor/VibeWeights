"""PT11E5 selectors. Synthetic unit fixtures use no experiment worlds."""
from copy import deepcopy
from itertools import product
from math import dist
import unittest
from unittest.mock import patch

from vibeweights import select11e as policy


class OfferSelection(unittest.TestCase):
    def setUp(self):
        self.offers = [((a/8, b/8, 0., 1.), i%2) for i, (a, b) in
                       enumerate(product(range(-4, 4), repeat=2))]
        self.initial = [(a, b, 0., 1.) for a, b in product((-1, 0, 1), repeat=2) if a or b]
        self.probs = [0.5]*64

    def test_polarity_and_surprise_cutoff(self):
        self.assertEqual(policy.surprise(self.offers, self.probs), list(range(40)))
        probs = [abs(y - i/64) for i, (_, y) in enumerate(self.offers)]
        before = deepcopy((self.offers, probs))
        with patch.object(policy, "_squared", wraps=policy._squared) as distance:
            self.assertEqual(policy.surprise(self.offers, probs), list(range(63, 23, -1)))
        distance.assert_not_called()
        self.assertEqual((self.offers, probs), before)
        flipped = [(x, 1-y) for x, y in self.offers]
        self.assertEqual(policy.surprise(flipped, probs), list(range(40)))

    def test_rounding_at_surprise_threshold(self):
        self.probs[40] += 1.e-14
        self.assertEqual(policy.surprise(self.offers, self.probs), list(range(40)))
        self.probs[40] += 1.e-10
        self.assertEqual(policy.surprise(self.offers, self.probs), [40]+list(range(39)))

    def test_cached_minima_match_full_recalculation(self):
        before = deepcopy((self.offers, self.initial))
        known, expected = self.initial.copy(), []
        for _ in range(40):
            gaps = [min(dist(x, y) for y in known)**2 for x, _ in self.offers]
            i = max(range(64), key=lambda j: round(gaps[j], 12))
            expected.append(i)
            known.append(self.offers[i][0])
        with patch.object(policy, "_squared", wraps=policy._squared) as distance:
            actual = policy.coverage(self.offers, self.initial)
        self.assertEqual(distance.call_count, 2228)
        self.assertEqual(distance.call_count, policy.DISTANCES)
        self.assertEqual(actual, expected)
        self.assertEqual(len(set(actual)), 40)
        self.assertEqual((self.offers, self.initial), before)
        self.assertEqual(actual, policy.coverage([(x, 1-y) for x, y in self.offers], self.initial))

    def test_original_index_breaks_nearly_equal_distance_ties(self):
        # Two points straddle the centre, with only a tiny vertical difference.
        initial = [(-1., 0., 0., 1.), (1., 0., 0., 1.)]
        initial += [(s, k/10, 0., 1.) for s in (-1, 1) for k in (1, 2, 3)]
        offers = [((.01, 0., 0., 1.), 1), ((-.01, -1.e-7, 0., 1.), 0)]
        offers += [((.25+i/100, 0., 0., 1.), 0) for i in range(62)]
        self.assertEqual(policy.coverage(offers, initial)[0], 0)
        offers[1] = ((-.01, -1.e-4, 0., 1.), 0)
        self.assertEqual(policy.coverage(offers, initial)[0], 1)

    def test_invalid_predictions_and_calibration(self):
        for bad in (True, float("nan"), float("inf"), -.1, 1.1, None):
            with self.assertRaises(ValueError):
                policy.surprise(self.offers, self.probs[:-1]+[bad])
        with self.assertRaises(ValueError):
            policy.surprise(self.offers, self.probs[:-1])
        for initial in (self.initial[:-1], self.initial[:-1]+[self.initial[0]],
                        self.initial[:-1]+[self.offers[0][0]], self.initial[:-1]+[(0., 1., 1., 1.)]):
            with self.assertRaises(ValueError):
                policy.coverage(self.offers, initial)

    def test_invalid_offers_even_outside_selection(self):
        x = self.offers[-1][0]
        for bad in (self.offers[0], (x, True), (x, 1.), (x, None), (x, 2), (x,),
                    ((0., 0., .3, 1.), 0), ((.2, .3, 0., False), 1),
                    ((float("nan"), 0., 0., 1.), 0), (x[:3], 1)):
            offers = self.offers[:-1]+[bad]
            with self.assertRaises(ValueError):
                policy.surprise(offers, self.probs)
            with self.assertRaises(ValueError):
                policy.coverage(offers, self.initial)
        with self.assertRaises(ValueError):
            policy.coverage(self.offers[:63], self.initial)
