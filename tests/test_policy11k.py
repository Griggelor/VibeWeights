"""Local horizon choices, novel plans, counterfactual checks and withdrawal."""
from copy import deepcopy
from sys import float_info
import unittest

from vibeweights.policy11k import plan, rank


class PolicyTests(unittest.TestCase):
    def test_prior_price_and_rounded_plan_ties(self):
        menu = ((1, 3), (0., .1))
        self.assertEqual(plan(*menu, [], .5), (1, 0.))
        # One check with unit weight. (.5 + .22)/3 = .24, versus .25 untried.
        history = [(.5, {(3, .1): .22})]
        self.assertEqual(plan(*menu, history, .5, price=.004), (3, .1))
        self.assertEqual(plan(*menu, history, .5, price=.005-1.e-13), (1, 0.))
        self.assertEqual(plan(*menu, history, .5, price=.005-1.e-11), (3, .1))
        tied = [(.5, {(3, 0.): .22, (1, .1): .22})]
        self.assertEqual(plan(*menu, tied, .5, price=0), (1, .1))

    def test_surprise_adapts_both_horizon_and_exploration(self):
        menu = ((1, 8), (0., .2))
        history = [(0., {(1, 0.): 0., (8, .2): 1.}), (1., {(1, 0.): 1., (8, .2): 0.})]
        saved = deepcopy(history)
        self.assertEqual(plan(*menu, history, 0.), (1, 0.))
        self.assertEqual(plan(*menu, history, 1.), (8, .2))
        self.assertEqual(history, saved)

    def test_weight_formula_and_withdrawal_preserve_elapsed_time(self):
        menu = ((1, 2), (0.,))
        # Delta=.25 halves the weight. One empty round gives .9/2, not .5.
        # Gain over the prior is .25*.45/2.45, between .045 and .046.
        rows = [(.25, {(2, 0.): 0}), (.5, {(1, 0.): 0})]
        self.assertEqual(plan(*menu, rows, .5, price=.045), (1, 0.))
        rows[-1][1].clear()
        self.assertEqual(plan(*menu, rows, .5, price=.045), (2, 0.))
        self.assertEqual(plan(*menu, rows, .5, price=.046), (1, 0.))
        self.assertEqual(plan(*menu, rows[:-1], .5, price=.046), (2, 0.))

    def test_plans_can_enter_leave_and_return(self):
        earlier = [(0., {(3, .1): 1., (97, .2): 0.})]
        self.assertEqual(plan((3,), (.1,), earlier, 0.), (3, .1))
        self.assertEqual(plan((3,), (.1, 1.5), earlier, 0.), (3, 1.5))
        self.assertEqual(plan((3, 97), (.1, .2), earlier, 0., price=0), (97, .2))
        many = tuple(range(1, 101))
        history = [(0., {(100, 99): 0.})]*1200
        self.assertEqual(plan(many, many, history, 0.), (100, 99))

    def test_count_discount_and_changing_candidate_pool(self):
        losses = {"β": .1, "new step": .14}
        counts = {"β": 3, "gone": 1}
        before = deepcopy((losses, counts))
        self.assertEqual(rank(losses, counts, 0.), "β")
        self.assertEqual(rank(losses, counts, .08), "β")
        self.assertEqual(rank(losses, counts, .09), "new step")
        self.assertEqual(before, (losses, counts))
        self.assertEqual(rank({"new step": -2., "β": -3.}, {}, 0.), "β")
        self.assertEqual(rank({"z": 2.+1.e-13, "a": 2.}, {}, 0.), "z")
        self.assertEqual(rank({"z": 2.+1.e-11, "a": 2.}, {}, 0.), "a")
        many = {str(i): .1 for i in range(1200)}
        self.assertEqual(rank({**many, "new": .1}, dict.fromkeys(many, 5), .1), "new")

    def test_invalid_menus_and_unavailable_records(self):
        for sizes in (None, (), [1], (1.,), (0,), (True,), (1, 1), (2, 1)):
            with self.subTest(sizes=sizes), self.assertRaises(ValueError):
                plan(sizes, (0,), [], 0)
        for bonuses in (None, (), [1], (1, 1.), (1, 0)):
            with self.subTest(bonuses=bonuses), self.assertRaises(ValueError):
                plan((1,), bonuses, [], 0)
        for bad in (None, (), [None], [[0]], [(0, None)], [(0, {"old": .1})],
                    [(0, {(0, 0.): .1})], [(0, {(4, -.1): .1})], [(0, {(1,): .1})]):
            with self.subTest(history=bad), self.assertRaises(ValueError):
                plan((1,), (0,), bad, 0)
        for x in (True, None, -.1, 1.1, float("inf"), float("nan")):
            for rows, surprise in (([], x), ([(x, {})], 0), ([(0, {(99, 99): x})], 0)):
                with self.subTest(value=x), self.assertRaises(ValueError):
                    plan((1,), (0,), rows, surprise)

    def test_invalid_rates_scores_names_and_counts(self):
        for x in (True, None, -.1, float("nan"), float("inf"), 10**400):
            with self.subTest(value=x):
                with self.assertRaises(ValueError):
                    plan((1,), (0,), [], 0., price=x)
                with self.assertRaises(ValueError):
                    plan((1,), (x,), [], 0.)
                with self.assertRaises(ValueError):
                    rank({"x": 0.}, {}, x)
        for x in (True, None, float("nan"), float("inf"), -float("inf"), 10**400):
            with self.subTest(value=x), self.assertRaises(ValueError):
                rank({"x": x}, {}, 0)
        for losses, counts in (({}, {}), ([], {}), ({"x": 0.}, []), ({" ": 0.}, {}),
                               ({"x": 0.}, {None: 2}), ({"x": 0.}, {"retired": True}),
                               ({"x": 0.}, {"retired": -1}), ({"x": 0.}, {"retired": 1.})):
            with self.subTest(losses=losses, counts=counts), self.assertRaises(ValueError):
                rank(losses, counts, 0)
        with self.assertRaises(ValueError):
            plan((2,), (0,), [], 0, price=float_info.max)
        with self.assertRaises(ValueError):
            rank({"x": -float_info.max}, {}, float_info.max)
