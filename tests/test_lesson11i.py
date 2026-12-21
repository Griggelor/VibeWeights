"""Integration boundaries for private choices, intervention and further growth."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    from lesson11i import (course, material, truth, execute, choice11i, EXTENDED,
                           VERSION, initial, ledger11i)
    from trial_rates07 import initial as random_base
finally:
    sys.path.pop(0)


class LessonTests(unittest.TestCase):
    def setUp(self):
        self.base = random_base(71)
        self.base["heads"]["switch"] = [1., 0., 0., 0., 0.]

    def lesson(self, rounds, *, version=VERSION, mode="learned", teacher=None, **kw):
        rows, _ = material(71, "split", set(), version, rounds)
        return course(self.base, 71, "split", mode, rows, teacher or
                      (lambda n, o, x: truth("split", n, o, x)), version=version, **kw)

    def test_all_six_together_and_fresh_judgement_cannot_change_current_choice(self):
        rows, _ = material(71, "split", set(), rounds=3)
        seen = []
        def intervene(n, o, x):
            seen.append((n, o, x))
            return truth("split", n, o, x) ^ (n == 3 and o == "a" and x in rows[2][o][2])
        before, after = self.lesson(3), self.lesson(3, teacher=intervene)
        self.assertEqual(len(seen), 54)
        self.assertEqual(before["states"], after["states"])
        a, b = (r["events"][-1]["a"] for r in (before, after))
        self.assertEqual(a["order"], ["learn", "recall", "grow", "spawn", "peer", "wait"])
        self.assertEqual(a["pick"], b["pick"])
        self.assertNotEqual(a["check"], b["check"])

    def test_queue_survives_recall_and_specialists_remain_independent(self):
        old = deepcopy(self.base)
        picks = ["spawn", "recall", "wait", "recall", "learn", "grow"]
        with patch.object(choice11i, "select", side_effect=[k for k in picks for _ in range(2)]):
            run = self.lesson(6)
        states = run["states"]
        for o in ("a", "b"):
            self.assertEqual([s[o][0] for s in states[:4]], [o+k for k in "0100"])
            self.assertEqual([e[o]["queued"] for e in run["events"]], [0, 0, 0, 4, 4, 0])
            self.assertEqual(states[0][o], states[3][o])
            self.assertEqual(states[4][o], states[run["events"][3][o]["source"]][o])
            self.assertNotEqual(states[4][o], states[5][o])
            self.assertEqual(len(states[6][o][2]), 1)
        self.assertEqual(old, self.base)

    def test_repeat_without_or_withdrawn_evidence_at_a_larger_budget(self):
        old = deepcopy(self.base)
        run = self.lesson(35, version=EXTENDED, budget=7)
        for intervention in (None, "exercise", "feedback"):
            revised = self.lesson(35, version=EXTENDED, budget=7, resume=run["checkpoint"],
                                  withdraw=intervention)
            fresh = self.lesson(35, version=EXTENDED, budget=7, withdraw=intervention)
            self.assertEqual(revised["saved"], fresh["saved"])
            self.assertEqual([s["b"] for s in run["states"]], [s["b"] for s in revised["states"]])
        self.assertEqual(old, self.base)
        with self.assertRaises(ValueError):
            self.lesson(35, version=EXTENDED, budget=6, resume=run["checkpoint"])
        with self.assertRaises(ValueError):
            ledger11i.restore(self.base, run["token"], 35, *run["checkpoint"])

    def test_program_can_exceed_experiment_depth_without_touching_the_core(self):
        old = deepcopy(self.base)
        pool = material(71, "stable", set(), rounds=1)[0][0]["a"][0]
        batch = [(x, truth("stable", 1, "a", x)) for x in pool]
        state = ("original", initial(self.base, 71)["a"], ())
        more = execute(self.base, state, batch, tuple("GLW"*6))
        self.assertEqual(len(more[2]), 12)
        self.assertEqual(state[2], ())
        self.assertEqual(old, self.base)
        with self.assertRaises(ValueError):
            execute(self.base, state, batch, ("L", "change_permissions"))

    def test_missing_teacher_is_not_a_label(self):
        with self.assertRaises(ValueError):
            self.lesson(1, teacher=lambda *_: True)
