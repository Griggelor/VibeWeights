"""Integration boundaries, chronology, restricted choice and private replay."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    import lesson11j as lesson
    import lesson_funding11j as money
    from trial_rates07 import initial
    from vibeweights.funding11j import optional
finally:
    sys.path.pop(0)


class StrategyIntegration(unittest.TestCase):
    def setUp(self):
        self.base = initial(77)
        self.base["heads"]["switch"] = [1., 0., 0., 0., 0.]

    def bank(self, count=18, **kw):
        rows, _ = lesson.material(77, "turn", set(), rounds=count)
        return lesson.course(self.base, 77, "turn", rows,
                             lambda n, o, x: lesson.truth("turn", n, o, x), **kw)

    def pay(self, mode="adaptive", version=money.VERSION, **kw):
        rows, _ = lesson.material(77, "turn", set(), version)
        return money.course(self.base, 77, "turn", mode, rows,
                            lambda n, o, x: lesson.truth("turn", n, o, x),
                            version=version, **kw)

    def test_choice_cannot_use_unfunded_tail_or_unlisted_candidate(self):
        answers = [0]*8+[1]*4
        scores = {"a": [.4]*12, "b": [.2]*12, "c": [.9]*12, "extra": [0.]*12}
        names = ("a", "b", "c")
        event = lesson.choose(names, scores, answers, 24)
        self.assertEqual(event["pick"], "b")
        self.assertEqual(lesson.choose(names, scores, [0]*12, 24), event)
        self.assertNotEqual(lesson.choose(names, scores, answers, 36)["pick"], event["pick"])
        with self.assertRaises(ValueError):
            lesson.choose(names, scores, answers, 25)

    def test_delayed_judgement_belongs_to_correct_winner_and_runner_up(self):
        h = lesson.History()
        event = dict(order=["x", "y", "z"], pick="y", loss={"x": .5, "y": .2, "z": .3})
        frame = dict(immediate={"x": .9, "y": .1, "z": .4}, delayed={})
        for _ in range(4):
            h.observe(event, frame)
        self.assertEqual(h.routes[0], {"y": [.1, None], "z": [.4, None]})
        h.observe(event, dict(frame, delayed={"x": .2, "y": .6, "z": .7}))
        self.assertEqual(h.widths[0], [3, .1, .6])
        self.assertEqual(h.routes[0], {"y": [.1, .6], "z": [.4, .7]})
        self.assertTrue(all(v[2] is None for v in h.widths[1:]))

    def test_withdraw_both_reviews_without_rewriting_their_own_decision(self):
        before = deepcopy(self.base)
        original = self.bank(21, modes=("adaptive",))
        for kind in ("immediate", "delayed"):
            revised = self.bank(21, modes=("adaptive",), withdraw=kind, resume=original["checkpoint"])
            fresh = self.bank(21, modes=("adaptive",), withdraw=kind)
            self.assertEqual(fresh["saved"], revised["saved"])
            self.assertEqual(original["events"]["adaptive"][:18], revised["events"]["adaptive"][:18])
            self.assertEqual([s["b"] for s in original["states"]], [s["b"] for s in revised["states"]])
            self.assertFalse(revised["frames"][17]["a"][kind])
        self.assertEqual(before, self.base)

    def test_checkpoint_binds_dormant_branch_and_parent(self):
        run = self.bank(16, modes=("adaptive",))
        fake = deepcopy(run["states"])
        fake[3]["a"]["fresh"][1][0][0] += .2
        bogus, _ = lesson.seal(self.base, run["token"], run["frames"], fake, run["events"]["adaptive"])
        with self.assertRaises(ValueError):
            lesson.restore(self.base, run["token"], (bogus, run["checkpoint"][1]))
        self.base["heads"]["old_b"][0] += .1
        with self.assertRaises(ValueError):
            lesson.restore(self.base, run["token"], run["checkpoint"])

    def test_funded_schedule_has_the_same_dose_per_head(self):
        before = deepcopy(self.base)
        for mode in ("adaptive", "random", "fixed"):
            run = self.pay(mode)
            for o in ("a", "b"):
                actions = [e[o]["action"] for e in run["events"]]
                self.assertEqual([actions.count(k) for k in ("R", "G", None)], [8, 8, 16])
                self.assertEqual(len(run["states"][-1][o][2]), 8)
        self.assertEqual(before, self.base)

    def test_differing_host_plan_cannot_reuse_archive(self):
        paid = self.pay()
        with self.assertRaises(ValueError):
            self.pay("fixed", resume=paid["checkpoint"])
        with self.assertRaises(ValueError):
            self.pay("adaptive", money.OPTIONAL, resume=paid["checkpoint"])
        self.assertEqual(self.pay(resume=paid["checkpoint"])["saved"], paid["saved"])
        with self.assertRaises(ValueError):
            self.pay(withdraw=("exercise", 12))

    def test_unspent_and_reopened_work(self):
        terms = [(.5, "G", -.6, None), (.5, "R", -.3, None)]
        self.assertIsNone(optional(.5, terms, ("R", "G")))
        self.assertEqual(optional(.5, terms, ("R", "G", "new")), "new")
        terms += [(.5, None, None, None)]*45
        self.assertIsNotNone(optional(.5, terms, ("R", "G")))
        self.assertIsNone(optional(.5, terms, ("R", "G"), explore=False))
        for actions in ((), ("a", "a"), ("a", None), ["x"]):
            with self.assertRaises(ValueError):
                optional(.1, [], actions)

    def test_unpaid_baseline_is_kept_for_later_checks(self):
        run = self.pay("open", money.OPTIONAL)
        for n, frame in enumerate(run["events"], 1):
            for o, e in frame.items():
                self.assertEqual(e["action"] is None, e["gain"] is None)
                if n <= 4 or run["events"][n-5][o]["action"] is None:
                    self.assertIsNone(e["later"])
                if e["action"] is None:
                    self.assertEqual(run["states"][n][o], run["baseline"][n][o])
