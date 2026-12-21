"""PT11G. Progress on paired probes and learning from prior rounds only."""
from copy import deepcopy
from itertools import permutations
import unittest

from vibeweights.progress11g import SOURCES, estimate, gain, select


class ProgressTests(unittest.TestCase):
    def test_gain_is_signed_mean_loss_reduction(self):
        self.assertEqual(gain([1, 0], [0, 1], [0, 1]), 1)
        self.assertEqual(gain([0, 1], [1, 0], [0, 1]), -1)
        self.assertEqual(gain((.5, .25), (.75, .5), (1, 0)), 0)
        self.assertEqual(gain([.5, .25], [.75, .25], [1, 0]), .09375)
        self.assertEqual(gain([2**-21, 0], [0, 0], [0, 1]), 2**-43)

    def test_gain_requires_complete_binary_labels_and_probabilities(self):
        for bad in (None, [], [0], [0, 1, 0], [False, 1], [1, -1], [2, 0],
                    [float("nan"), 1], [0, float("inf")], ["1", 1]):
            for i in range(3):
                args = [[0, 1]] * 3
                args[i] = bad
                with self.subTest(bad=bad, slot=i), self.assertRaises(ValueError):
                    gain(*args)
        with self.assertRaises(ValueError):
            gain([0, 1], [0, 1], [1., 0.])

    def test_window_counts_observations_per_source(self):
        history = [("own", -1)] + [("peer", -1), ("own", .5)] * 8
        self.assertEqual(estimate([], "own"), 0)
        self.assertEqual(estimate(history[:1], "own"), -.5)
        self.assertEqual(estimate(history, "own"), 4/9)
        self.assertEqual(estimate(history, "peer"), -8/9)
        self.assertEqual(estimate(history, "mix"), 0)
        self.assertEqual(estimate(history + [["own", -.5]], "own"), 3/9)

    def test_withdrawn_probes_preserve_schedule_and_leave_the_window(self):
        history = [("own", 1)] + [("own", .5)] * 7 + [("own", None)]
        self.assertEqual(estimate(history, "own"), 4.5 / 9)
        self.assertEqual(estimate(history + [("own", 0)], "own"), 3.5 / 9)
        self.assertEqual(select("progress", history, SOURCES), "peer")  # Round ten
        self.assertEqual(select("cycle", history, SOURCES), "peer")
        erased = [("own", None)] * 5 + [("peer", .25)]
        self.assertEqual(estimate(erased, "own"), 0)
        self.assertEqual(select("progress", erased, SOURCES), "peer")

    def test_schedules_for_all_orders_and_modes(self):
        values = dict(own=-.75, peer=.75, mix=0., make=.125)
        for order in permutations(SOURCES):
            exploration = dict(zip((5, 10, 15, 20), order))
            for mode in (*SOURCES, "cycle", "progress", "reverse"):
                history = []
                for r in range(1, 25):
                    if mode in SOURCES:
                        expected = mode
                    elif mode == "cycle" or r <= 4:
                        expected = order[(r-1) % 4]
                    else:
                        expected = exploration.get(r, "peer" if mode == "progress" else "own")
                    choice = select(mode, history, order)
                    self.assertEqual(choice, expected, (order, mode, r))
                    history.append((choice, values[choice]))

    def test_ties_use_order_after_rounding_only_for_selection(self):
        order = ("mix", "make", "peer", "own")
        history = [(s, 0) for s in order] + [("own", 1.e-12)]
        self.assertGreater(estimate(history, "own"), 0.)
        for mode in ("progress", "reverse"):
            self.assertEqual(select(mode, history, order), "mix")
        history[-1] = ("own", 2.e-12)
        self.assertEqual(select("progress", history, order), "own")

    def test_heads_have_no_shared_state_and_history_is_unchanged(self):
        a = [(s, 0.) for s in SOURCES] + [("mix", .125)]
        b = [(s, 0.) for s in SOURCES] + [("make", .125)]
        saved = deepcopy((a, b))
        self.assertEqual(select("progress", a, SOURCES), "mix")
        self.assertEqual(select("progress", b, SOURCES), "make")
        self.assertEqual(select("progress", a, SOURCES), "mix")
        self.assertEqual((a, b), saved)

    def test_reject_invalid_history_even_outside_window_or_fixed_policy(self):
        for bad in (None, ("own",), ("own", 0, 1), ("other", 0), ("own", False),
                    ("peer", float("nan")), ("mix", 1.01), ("make", -1.01)):
            history = [bad] + [("own", 0)] * 8
            with self.subTest(item=bad), self.assertRaises(ValueError):
                estimate(history, "own")
            with self.assertRaises(ValueError):
                select("own", history, SOURCES)
        with self.assertRaises(ValueError):
            estimate(None, "own")
        with self.assertRaises(ValueError):
            estimate([], "cycle")

    def test_reject_unknown_modes_and_non_permutations(self):
        for order in (None, list(SOURCES), SOURCES[:-1], ("mix",) * 4,
                      ("own", "peer", "mix", "oracle"), ("own", "peer", "mix", [])):
            with self.subTest(order=order), self.assertRaises(ValueError):
                select("progress", [], order)
        with self.assertRaises(ValueError):
            select("oracle", [], SOURCES)
