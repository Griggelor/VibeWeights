"""Opportunity cost, local gains and exhaustion of a private funded schedule."""
from copy import deepcopy
from math import sqrt
import unittest

from vibeweights.funding11j import choose


class FundingTests(unittest.TestCase):
    def test_only_available_slot_and_exhausted_candidates(self):
        rows = [(.3, "a", -1, -1), (.3, "b", 1, 1)]
        self.assertIsNone(choose(.3, rows, {None: 2, "a": 0, "b": 0}))
        self.assertEqual(choose(.3, rows, {None: 0, "a": 1, "b": 0}), "a")
        self.assertEqual(choose(.3, rows, {None: 0, "a": 1, "b": 0, "c": 2}), "c")
        self.assertIsNone(choose(.3, [], {None: 10**400}))

    def test_quantile_includes_this_round_free_and_retired_actions(self):
        rows = [(.1, None, None, None), (.2, "old", None, None),
                (.3, "retired", 0, 0), (.4, None, None, None)]
        # Five sorted values with .25 at index 2. Equality permits paying.
        self.assertEqual(choose(.25, rows, {"x": 1, None: 1}), "x")
        self.assertIsNone(choose(.25, rows, {"x": 2, None: 3}))
        self.assertIsNone(choose(.01, rows, {"x": 3, None: 1}))
        self.assertEqual(choose(.01, rows, {"x": 5, None: 1}), "x")
        self.assertEqual(choose(.01, [], {None: 10**400, "z": 1}), "z")

    def test_gain_cutoff_only_when_free_is_available(self):
        rows = [(.6, "a", -1, None), (.6, "b", None, -.4)]
        self.assertIsNone(choose(.6, rows, {None: 1, "a": 1, "b": 1}))
        self.assertEqual(choose(.6, rows, {None: 0, "a": 1, "b": 1}), "b")
        zero = -.03/sqrt(2)
        for d, wanted in ((0, None), (1.e-13, None), (3.e-12, "a")):
            self.assertEqual(choose(.6, [(.6, "a", zero+d, None)], {None: 1, "a": 1}), wanted)

    def test_delayed_gain_and_withdrawal(self):
        quotas = {"a": 2, "b": 1, None: 0}
        first = [(.4, "b", .3, None)]
        self.assertEqual(choose(.4, first+[(.4, "a", .5, None)], quotas), "a")
        self.assertEqual(choose(.4, first+[(.4, "a", .5, -.8)], quotas), "b")
        self.assertEqual(choose(.4, first+[(.4, "a", None, .5)], quotas), "a")
        self.assertEqual(choose(.4, first+[(.4, "a", None, None)], quotas), "b")
        # A pair contributes once. Double counting .2 would incorrectly beat .3.
        self.assertEqual(choose(.4, first+[(.4, "a", .2, .2)], quotas), "b")

    def test_condition_on_surprise_and_elapsed_rounds(self):
        quotas = {None: 0, "a": 1, "b": 1}
        rows = [(.1, "a", .5, .5), (.9, "b", .5, .5)]
        self.assertEqual(choose(.1, rows, quotas), "a")
        self.assertEqual(choose(.9, rows, quotas), "b")
        self.assertEqual(choose(.5, rows, quotas), "b")
        earlier, later = [(.4, "a", .5, None)], [(.4, "b", .4, None)]
        self.assertEqual(choose(.4, earlier+later, quotas), "a")
        self.assertEqual(choose(.4, earlier+[(.4, "a", None, None)]*6+later, quotas), "b")

    def test_exploration_order_large_inventory_and_new_candidate(self):
        quotas = {"z": 1, "a": 3, None: 0}
        self.assertEqual(choose(.5, [], quotas), "z")
        # The unseen action's exploration term beats one weak positive result.
        self.assertEqual(choose(.5, [(.5, "z", .005, None)], quotas), "a")
        self.assertEqual(choose(.5, [(.5, "z", .01, None)], quotas), "z")
        many = {str(i): 1 for i in range(1200)}
        many.update({None: 0, "new": 1})
        rows = [[.2, str(i), -.2, None] for i in range(1200)]
        self.assertEqual(choose(.2, rows, many), "0")  # old outcomes have faded
        many = {"new": 1, **many}
        self.assertEqual(choose(.2, rows, many), "new")
        before = deepcopy((rows, many))
        self.assertEqual(choose(.2, rows, many), "new")
        self.assertEqual((rows, many), before)

    def test_schedule_exhausts_all_slots_and_permits_return(self):
        quotas = {None: 7, "more checks": 3, "neuron": 8, "trial": 2}
        rows = []
        for i in range(sum(quotas.values())):
            surprise = i % 4 / 3
            action = choose(surprise, rows, quotas)
            self.assertGreater(quotas[action], 0)
            quotas[action] -= 1
            rows.append((surprise, action, None if action is None else -.9, None))
        self.assertFalse(any(quotas.values()))
        with self.assertRaises(ValueError):
            choose(0, rows, quotas)

    def test_validation_precedes_forced_choice_and_ignores_no_invalid_rows(self):
        for quotas in (None, {}, {"a": 1}, {None: 0}, {None: True}, {None: 1.},
                       {None: 1, "x": -1}, {None: 1, " ": 0}, {None: 1, 3: 0}):
            with self.subTest(quotas=quotas), self.assertRaises(ValueError):
                choose(.1, [], quotas)
        only = {None: 1}
        for history in (None, (), [{}], [(1, "x")], [(1, None, 0, None)],
                        [(1, None, None, 0)], [(1, "", None, 0)]):
            with self.subTest(history=history), self.assertRaises(ValueError):
                choose(.1, history, only)
        for x in (True, "0", -1.1, 1.1, float("inf"), float("nan")):
            with self.subTest(x=x), self.assertRaises(ValueError):
                choose(x, [], only)
            for record in ((x, "retired", None, None), (0, "retired", x, None),
                           (0, "retired", None, x)):
                with self.subTest(record=record), self.assertRaises(ValueError):
                    choose(0, [record], only)
