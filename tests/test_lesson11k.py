"""Chronology, revocation and private growth across the three PT11K trials."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    import lesson11k as lesson
    import lesson_criterion11k as learned
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


class ReviewIntegration(unittest.TestCase):
    def setUp(self):
        self.base = initial(77)
        self.base["heads"]["switch"] = [1., 0., 0., 0., 0.]

    def course(self, mode="adaptive", setting="temporary", rounds=32, **kw):
        factory = learned.Evaluator if mode in learned.MODES else None
        version = learned.VERSION if factory else lesson.OPEN if mode in ("open", "all") else lesson.VERSION
        rows, _ = lesson.material(77, setting, set(), version, rounds)
        return lesson.course(self.base, 77, setting, mode, rows,
                             lambda n, o, x: lesson.truth(setting, n, o, x),
                             version=version, factory=factory, **kw)

    def test_return_cannot_be_anticipated(self):
        before = deepcopy(self.base)
        for mode in ("adaptive", "learned", "open"):
            a = self.course(mode)
            b = self.course(mode, "lasting")
            for key, end in (("events", 24), ("states", 25)):
                self.assertEqual(a[key][:end], b[key][:end])
                self.assertEqual([x["b"] for x in a[key]], [x["b"] for x in b[key]])
            self.assertNotEqual(a["events"][24]["a"]["labels"], b["events"][24]["a"]["labels"])
        self.assertEqual(self.base, before)

    def test_delay_needs_every_pair_and_an_independent_ninth(self):
        run = self.course("lag8")
        a = [e["a"] for e in run["events"]]
        self.assertEqual([e["trained"] for e in a[:9]], [0]*7+[4, 5])
        self.assertEqual([len(e["audit"]) for e in a], [0]*8+[3]*24)
        revised = self.course("lag8", resume=run["checkpoint"], withdraw="check")
        for group in revised["events"][24:]:
            self.assertEqual(group["a"]["trained"], 0)
            self.assertEqual(group["a"]["audit"], [])
            self.assertEqual(group["b"]["trained"], 5)
        self.assertEqual(revised["events"][24]["a"]["scores"], a[24]["scores"])
        self.assertEqual(run["states"][25], revised["states"][25])

    def test_rebuild_private_judge_and_pending_work(self):
        run = self.course("learned")
        for kind in (None, *lesson.CASES):
            revised = self.course("learned", resume=run["checkpoint"], withdraw=kind)
            fresh = self.course("learned", withdraw=kind)
            self.assertEqual(revised["saved"], fresh["saved"])
            self.assertEqual(revised["judges"], fresh["judges"])
            self.assertEqual(run["judges"]["b"], revised["judges"]["b"])
            self.assertEqual(revised["checkpoint"], run["checkpoint"])
            if kind:
                with self.assertRaises(ValueError):
                    lesson.ledger11i.restore(self.base, run["token"], 32,
                                            revised["saved"][0], run["saved"][1])

    def test_receipt_binds_archive_mode_setting_and_base(self):
        run = self.course()
        for args in (("one",), ("adaptive", "lasting"), ("open",)):
            with self.assertRaises(ValueError):
                self.course(*args, resume=run["checkpoint"])
        states = deepcopy(run["states"][:25])
        states[2]["a"][1][0][0] += .2
        body, _ = lesson.ledger11i.seal(self.base, run["token"], run["events"][:24], states)
        with self.assertRaises(ValueError):
            self.course(resume=(body, run["checkpoint"][1]))
        self.base["heads"]["old_b"][0] += .1
        with self.assertRaises(ValueError):
            self.course(resume=run["checkpoint"])

    def test_inconsistent_judge_is_rejected_even_with_resealed_history(self):
        run = self.course("learned")
        events = run["events"][:24]
        events[10]["a"]["centers"] += 1
        checkpoint = lesson.ledger11i.seal(self.base, run["token"], events, run["states"][:25])
        with self.assertRaisesRegex(ValueError, "inconsistent private scorer"):
            self.course("learned", resume=checkpoint)

    def test_no_hidden_limit_at_eight_or_thirty_two(self):
        memory = lesson.Memory(self.base, None, expanding=True)
        for j in range(1, 38):
            checks = {(h, b): float(h != 36) for h in range(1, j+1) for b in lesson.BONUSES}
            memory.history.append((.1, checks if j != 12 else {}))
        self.assertEqual(memory.plan("open", 38, .1), (36, 0.))
        self.assertEqual(memory.plan("capped", 38, .1), (1, 0.))
        run = self.course("all", rounds=38)
        for n, event in enumerate(run["events"], 1):
            self.assertEqual(event["a"]["h"], n)
            self.assertEqual(len(event["a"]["feedback"]), n*3)
        self.assertEqual(run["saved"], self.course("all", rounds=38, resume=run["checkpoint"])["saved"])

    def test_missing_check_is_an_empty_round(self):
        run = self.course("open", withdraw="check")
        a = run["events"][24]["a"]
        self.assertEqual(a["feedback"], [])
        self.assertEqual(a["test"], {})
        self.assertEqual(len(run["events"][25]["a"]["feedback"]), 78)
        self.assertEqual(len(run["events"][24]["b"]["feedback"]), 75)
        with self.assertRaises(ValueError):
            self.course("open", withdraw="invalid")
