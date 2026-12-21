"""PT11I. A local ranking rule with an open candidate set."""
from copy import deepcopy
import json
import unittest

from vibeweights.choice11i import scores, select


class ChoiceTests(unittest.TestCase):
    def test_rounding_affects_only_selection_and_uses_current_order(self):
        tiny = 2**-42
        current = {"z": tiny, "a": 0}
        history = [{"a": (1, 1), "z": (0, 0)}]
        self.assertEqual(list(scores(current, history).items()), list(current.items()))
        self.assertEqual(select(current, history), "z")
        self.assertEqual(select({"z": 4*tiny, "a": 0}, history), "a")

    def test_age_runs_even_when_missing_and_only_observations_add_weight(self):
        history = [{"old": (0, 1), "gone": (1, 0)}, {},
                   {"late": (1, 0)}, {"old": (.75, .25)}]
        current = {"new": .1, "old": .25, "late": .2}
        result = scores(current, history)
        self.assertEqual(list(result), list(current))
        self.assertAlmostEqual(result["old"], .25 + (.8**3 - .5)/(5 + .8**3))
        self.assertAlmostEqual(result["late"], .2 - .8/(4 + .8))
        self.assertEqual(result["new"], .1)
        self.assertEqual(select(current, history), "late")
        self.assertEqual(select(current, history, 0), "new")
        self.assertEqual(select({"new": 0, "old": .25}, history), "new")

    def test_local_histories_can_reverse_a_choice_without_clipping(self):
        current = {"a": 0, "b": 1}
        first = [{"a": (0, 1), "b": (1, 0)}]
        second = [{"a": (1, 0), "b": (0, 1)}]
        self.assertEqual(select(current, first, 3), "b")
        self.assertEqual(scores(current, second), {"a": -.2, "b": 1.2})
        self.assertEqual(select(current, second, 3), "a")
        self.assertEqual(select(current, first, 3), "b")

    def test_json_replay_is_pure(self):
        history = [{"z": (.1, .9)}, {"a": [.6, .2]}]
        current = {"z": .25, "a": .3}
        original = deepcopy((current, history))
        restored = json.loads(json.dumps(original))
        for f in (scores, select):
            self.assertEqual(f(current, history), f(*restored))
            self.assertEqual((current, history), original)
            self.assertEqual(restored, json.loads(json.dumps(original)))

    def test_no_candidate_or_history_cutoff(self):
        current = {str(i): 1 for i in range(100_000)}
        current["unseen"] = .9
        self.assertEqual(select(current, []), "unseen")
        history = [{"old": (0, 1)}] + [{} for _ in range(500)]
        self.assertEqual(scores({"old": 0}, history)["old"], .8**500/(4 + .8**500))

    def test_invalid_inputs_including_inactive_candidates_and_zero_strength(self):
        ok = {"a": .25}
        bad = [None, True, "0.5", float("nan"), float("inf"), -1, 1.01, 10**400]
        cases = [(None, [], 1), ({}, [], 1), ([], [], 1), (ok, (), 1),
                 (ok, None, 1), (ok, [[]], 1)]
        for name in (None, 42, "", "   "):
            cases.extend([({name: 0}, [], 1), (ok, [{name: (0, 0)}], 0)])
        for value in bad:
            cases.extend([({"a": value}, [], 1), (ok, [{"gone": (value, 0)}], 0),
                          (ok, [{"gone": (0, value)}], 0)])
        for pair in (None, "12", [1], (0, 1, 0), {0: 1, 1: 0}):
            cases.append((ok, [{"gone": pair}], 0))
        for strength in (None, True, "1", float("nan"), float("inf"), -1, 10**400):
            cases.append((ok, [], strength))
        for f in (scores, select):
            for args in cases:
                with self.subTest(f=f.__name__, args=args), self.assertRaises(ValueError):
                    f(*args)
