"""Check incremental retention against direct recomputation on ordered histories."""
from math import fsum
from random import Random
import unittest

from vibeweights.retention11h import Tracker, pick, start


def reference(errors, penalty):
    begin = 0
    for end, error in enumerate(errors):
        if error is not None:
            points = [(j, errors[j]) for j in range(begin, end + 1) if errors[j] is not None]
            best = penalty
            for k in range(2, len(points) - 1):
                a, b = points[:k], points[k:]
                rise = fsum(v for _, v in b)/len(b) - fsum(v for _, v in a)/len(a)
                score = round(max(0., rise)**2 * len(a)*len(b)/len(points), 12)
                if score > best:
                    best, begin = score, b[0][0]
        yield begin


class RetentionTests(unittest.TestCase):
    def test_strict_increase_with_support_on_both_sides(self):
        for errors in ([], [None]*100, [0, 1, 1], [0, 0, 1], [1, 1, 0, 0]):
            self.assertEqual(start(errors, 0), 0)
        self.assertEqual(start([0, 0, .5, .5], .25), 0)
        self.assertEqual(start([0, 0, .5, .5 + 1.e-14], .25), 0)
        self.assertEqual(start([0, 0, .5, .5 + 1.e-10], .25), 2)
        self.assertEqual(start([0, 0, .5, 1, 1], .6), 2)

    def test_missing_rounds_preserve_indices_and_removal_can_undo_a_split(self):
        history = [None, 0, 0, None, None, .8, None, 1]
        self.assertEqual(start(history), 5)
        self.assertEqual(start(history + [None]), 5)
        history[-1] = None
        self.assertEqual(start(history), 0)
        self.assertEqual(start(history + [1]), 5)

    def test_no_horizon_or_shared_head_state(self):
        a, b = Tracker(), Tracker()
        for _ in range(1024):
            self.assertEqual(a.push(.05), 0)
            self.assertEqual(b.push(.95), 0)
        for _ in range(2):
            left, right = a.push(.5), b.push(.5)
        self.assertEqual((left, right), (1024, 0))
        self.assertEqual(a.push(.95), 1024)
        self.assertEqual(a.push(.95), 1026)

    def test_every_prefix_matches_direct_reference_with_gaps(self):
        r = Random(801)
        for penalty in (0, .12, .4, 2):
            for _ in range(8):
                xs = [None if r.random() < .2 else r.random() for _ in range(80)]
                tracker = Tracker(penalty)
                expected = list(reference(xs, penalty))
                self.assertEqual([tracker.push(x) for x in xs], expected)
                self.assertEqual(start(xs, penalty), expected[-1])

    def test_invalid_inputs_are_not_observations(self):
        tracker = Tracker()
        tracker.push(0)
        for bad in (True, -1, 1.1, float("inf"), float("nan"), [], "0"):
            with self.assertRaises(ValueError):
                tracker.push(bad)
            with self.assertRaises(ValueError):
                start([0, bad])
        for bad in (True, -1, float("inf"), float("nan"), None, "1"):
            with self.assertRaises(ValueError):
                Tracker(bad)
        with self.assertRaises(ValueError):
            start("00")
        self.assertEqual([tracker.push(v) for v in [0, 1, 1]], [0, 0, 2])

    def test_candidate_count_and_tie_order(self):
        self.assertEqual(pick((.2,)), 0)
        self.assertEqual(pick([0., 1.e-14, 0., 0.]), 1)
        self.assertEqual(pick([0., 1.e-10, 0., 0.]), 0)
        self.assertEqual(pick([1, 1, 0, 0]), 2)
        self.assertEqual(pick([1.]*100 + [0.]), 100)
        for bad in ([], None, [True], [.2, float("nan")], [.1, -.1], [0., 2]):
            with self.assertRaises(ValueError):
                pick(bad)
