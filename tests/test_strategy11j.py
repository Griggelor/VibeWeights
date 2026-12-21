"""Budget and candidate decisions from local, partially observed feedback."""
from copy import deepcopy
import json
import unittest

from vibeweights.strategy11j import allocate, shortlist


class StrategyTests(unittest.TestCase):
    def test_width_priors_and_ties(self):
        self.assertEqual(allocate((1, 2, 4, 8), []), 4)
        self.assertEqual(allocate((1, 2, 4), [(2, 1, None)]), 1)
        self.assertEqual(allocate((1, 3, 5), [(3, .25 + 1.e-13, None)], explore=False), 3)
        self.assertEqual(allocate((1, 3, 5), [(3, .25 + 1.e-11, None)], explore=False), 1)
        self.assertEqual(allocate((99,), [(4, .1, None)]), 99)

    def test_exploration_bonus_can_change_budget(self):
        rows = [(2, .21, None)]
        # Tested .23666... versus unseen .25. With bonuses .19424... versus .19.
        self.assertEqual(allocate((1, 2), rows, explore=False), 2)
        self.assertEqual(allocate((1, 2), rows), 1)

    def test_delay_changes_width_and_proposal_and_can_be_retracted(self):
        rows = [(1, 0, .8)]
        review = [{"a": (0, .8), "b": (.2, None)}]
        self.assertEqual(allocate((1, 2), rows, delay=False), 1)
        self.assertEqual(allocate((1, 2), rows), 2)
        self.assertEqual(shortlist(("a", "b"), review, 1, delay=False), ("a",))
        self.assertEqual(shortlist(("a", "b"), review, 1), ("b",))
        review[0]["a"] = (0, None)
        self.assertEqual(shortlist(("a", "b"), review, 1), ("a",))
        self.assertEqual(allocate((1, 2), [(1, None, 0)]), 1)
        self.assertEqual(allocate((1, 2), [(1, None, 0)], delay=False), 2)

    def test_recency_round_weight_and_unavailable_options(self):
        names = ("old", "new", "unseen")
        first = {"old": (0, 0), "obsolete": (.1, .2)}
        last = {"new": (.02, None)}
        self.assertEqual(shortlist(names, [first, last], 1, explore=False), ("old",))
        # Two observations in one round share its weight. An empty round still ages it.
        self.assertEqual(shortlist(names, [first, {}, last], 1, explore=False), ("new",))
        self.assertEqual(allocate((1, 3), [(1, 0, 0), (2, None, None), (3, .02, None)],
                                  explore=False), 3)
        self.assertEqual(shortlist(names, [first, last], 1), ("unseen",))

    def test_revisit_exactly_at_menu_age_and_preserve_leader(self):
        names = ("best", "next", "bad", "last", "more", "worst")
        rows = [{k: (i/6, None) for i, k in enumerate(names)}]
        rows.extend({"best": (0, 0), "next": (.2, .1)} for _ in range(4))
        self.assertEqual(shortlist(names, rows, 2), ("best", "next"))
        rows.append({"best": (0, None), "next": (.1, .1)})
        self.assertEqual(shortlist(names, rows, 2), ("best", "bad"))
        self.assertEqual(shortlist(names, rows, 2, explore=False), ("best", "next"))
        rows.append({"best": (0, 0), "bad": (None, None)})
        self.assertEqual(shortlist(names, rows, 2), ("best", "last"))

    def test_new_names_are_considered_and_can_become_preferred(self):
        names = ("β", "α", "δ", "γ")
        rows = [{"β": (.0, .0), "α": (.1, .1)}]
        self.assertEqual(shortlist(names, rows, 2), ("β", "δ"))
        rows.append({"β": (.0, None), "δ": (0., None)})
        self.assertEqual(shortlist(names, rows, 2), ("β", "γ"))
        rows.extend({"β": (1., None), "δ": (0., None)} for _ in range(4))
        self.assertEqual(shortlist(names, rows, 1, explore=False), ("δ",))
        self.assertEqual(shortlist(names, [], 4), names)

    def test_json_roundtrip_pure_unbounded_history_and_menu(self):
        names = tuple(str(i) for i in range(1001))
        history = [{names[-1]: (0, .1)} for _ in range(1200)]
        saved = deepcopy(history)
        restored = json.loads(json.dumps(history))
        self.assertEqual(shortlist(names, history, 2), (names[-1], names[0]))
        self.assertEqual(shortlist(names, restored, 2), shortlist(names, history, 2))
        self.assertEqual(history, saved)
        self.assertEqual(allocate((5, 6), [[5, 0, 0]]), 5)

    def test_invalid_shape_loss_and_controls(self):
        for widths in (None, (), [1], (2, 1), (2, 2), (True,), (1.,), (0,), (-1,)):
            with self.subTest(widths=widths), self.assertRaises(ValueError):
                allocate(widths, [])
        for names in (None, (), ["a"], ("",), ("  ",), (1,), ("a", "a")):
            with self.subTest(names=names), self.assertRaises(ValueError):
                shortlist(names, [], 1)
        for size in (0, 2, 1., True, None):
            with self.subTest(size=size), self.assertRaises(ValueError):
                shortlist(("a",), [], size)
        for rows in (None, (), [None], [[2]], [(False, 1, 0)], [(0, None, None)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                allocate((1,), rows)
        for rows in (None, (), [[]], [{1: (1, 0)}], [{"a": ()}], [{"": (None, None)}]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                shortlist(("a",), rows, 1)
        for value in (True, -.1, 1.1, float("inf"), float("nan"), "0"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                allocate((1,), [(2, value, None)])
            with self.subTest(value=value), self.assertRaises(ValueError):
                shortlist(("x",), [{"gone": (0, value)}], 1, delay=False)
        for controls in (dict(explore=1), dict(delay=None)):
            with self.assertRaises(ValueError):
                allocate((1,), [], **controls)
            with self.assertRaises(ValueError):
                shortlist(("x",), [], 1, **controls)
