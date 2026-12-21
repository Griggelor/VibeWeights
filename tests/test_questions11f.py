"""Small synthetic fixtures for PT11F offer and receiver policies."""
from copy import deepcopy
from math import dist
import unittest
from unittest.mock import patch

from vibeweights import questions11f as q


class QuestionPolicyTests(unittest.TestCase):
    def setUp(self):
        self.own = [(i/32., 0., 0., 1.) for i in range(32)]
        self.incoming = [(i/32., 1., 0., 1.) for i in range(32)]
        self.p = [i/32. for i in range(32)]

    def test_sender_returns_indices_in_source_order(self):
        before = deepcopy((self.own, self.p))
        self.assertEqual(q.offer("uncertain", self.own, self.p), list(range(12, 20)))
        self.assertEqual(q.offer("confident", self.own, self.p), [0,1,2,3,4,29,30,31])
        self.assertEqual(q.offer("random", self.own, self.p), list(range(8)))
        for policy in q.POLICIES:
            self.assertEqual(q.offer(policy, self.own, self.p),
                             q.offer(policy, self.own, [1-p for p in self.p]))
        self.assertEqual(before, (self.own, self.p))

    def test_diversity_keeps_a_shortlist_and_breaks_spatial_ties(self):
        with patch.object(q, "dist", wraps=dist) as metric:
            ids = q.offer("diverse", self.own, [.5]*32)
        self.assertEqual(metric.call_count, 84)
        self.assertEqual(ids, [0,3,5,7,9,11,13,15])
        # Ties in distance are resolved by input index even with reversed score order.
        scores = [.5] + [.5 + (32-i)/100 for i in range(1,16)] + [0.]*16
        self.assertEqual(q.offer("diverse", self.own, scores), ids)

    def test_receiver_can_reject_every_offer_or_replace_its_own(self):
        self.assertEqual(q.accept(self.own, self.p, [], []), list(range(12,20)))
        for n in (8,32):
            x = self.incoming[:n]
            self.assertEqual(q.accept(self.own, self.p, x, [1.]*n), list(range(12,20)))
            self.assertEqual(q.accept(self.own, [0.]*32, x, [.5]*n), list(range(32,40)))
        self.assertEqual(q.accept(self.own, self.p, self.incoming, self.p),
                         [14,15,16,17,18,47,48,49])

    def test_rounding_at_boundary_favors_earlier_input(self):
        p = [.5]*7 + [.5 + 1.e-14]*25
        self.assertEqual(q.accept(self.own, p, self.incoming[:8], [.5]*8), list(range(8)))
        p[7:] = [.5 + 1.e-10]*25
        self.assertEqual(q.accept(self.own, p, self.incoming[:8], [.5]*8), [*range(7),32])

    def test_bad_or_repeated_coordinates_even_outside_selection(self):
        x = self.own[-1]
        for bad in (self.own[0], (x,0), x+(1,), list(x), x[:3], (0.,0.,0.,False),
                    (True,0.,0.,1.), (0.,0.,0.,0.), (0.,0.,-2.,1.), (0.,float("nan"),0.,1.)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                q.offer("random", self.own[:-1]+[bad], self.p)
        with self.assertRaises(ValueError):
            q.accept(self.own, self.p, self.own[:8], self.p[:8])

    def test_bad_policy_size_and_probability(self):
        with self.assertRaises(ValueError):
            q.offer("unknown", self.own, self.p)
        with self.assertRaises(ValueError):
            q.offer("random", self.own[:31], self.p[:31])
        with self.assertRaises(ValueError):
            q.accept(self.own, self.p, self.incoming[:9], self.p[:9])
        for bad in (True, -.1, 1.1, float("nan"), float("inf"), (.5,1), None):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                q.accept(self.own, self.p, self.incoming, self.p[:-1]+[bad])
        with self.assertRaises(ValueError):
            q.accept(self.own, self.p, [], [.5])
