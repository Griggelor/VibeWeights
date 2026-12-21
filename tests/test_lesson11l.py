"""Chronology, receipts, matched questions and expansion beyond a single trial."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    import lesson11l as lesson
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


class TrustIntegration(unittest.TestCase):
    def setUp(self):
        self.base = initial(77)
        self.base["heads"]["switch"] = [1., 0., 0., 0., 0.]

    def teach(self, mode="trust", setting="temporary", rounds=32, teacher=None, **kw):
        version = next(v for v, modes in lesson.MODES.items() if mode in modes)
        rows, _ = lesson.material(77, setting, set(), version, rounds)
        return lesson.course(self.base, 77, setting, version, mode, rows,
                             teacher or (lambda *a: lesson.truth(setting, *a)), **kw)

    def test_return_and_lasting_share_prefix_and_other_head(self):
        original = deepcopy(self.base)
        for mode in ("trust", "active", "invent"):
            back = self.teach(mode)
            stay = self.teach(mode, "lasting")
            for key, end in (("states", 25), ("events", 24)):
                self.assertEqual(back[key][:end], stay[key][:end])
                self.assertEqual([x["b"] for x in back[key]], [x["b"] for x in stay[key]])
            self.assertEqual(back["private"]["b"], stay["private"]["b"])
            self.assertNotEqual(back["events"][24]["a"]["labels"], stay["events"][24]["a"]["labels"])
        self.assertEqual(original, self.base)

    def test_pending_credit_has_a_source_and_cannot_teach_early(self):
        log = [e["a"] for e in self.teach("trust", rounds=8)["events"]]
        self.assertEqual([e["centers"] for e in log[:2]], [0, 0])
        self.assertEqual([e["outcome"] for e in log[:2]], [{}, {}])
        self.assertEqual([e["scores"] for e in log[:3]], [e["loss"] for e in log[:3]])
        for i, frame in enumerate(log[2:]):
            source = log[i]
            self.assertEqual(source["advice"].keys(), frame["errors"].keys())
            for m, k in source["advice"].items():
                self.assertEqual(frame["errors"][m], frame["outcome"][k]-source["loss"][k])
        accepted = self.teach("accepted", rounds=8)["events"]
        for i, frame in enumerate(accepted[2:]):
            self.assertEqual(list(frame["a"]["errors"]), [accepted[i]["a"]["advisor"]])

    def test_rebuild_uses_no_teacher_for_sealed_prefix(self):
        original = self.teach("invent")

        def confirm(n, o, x):
            self.assertGreater(n, 24)
            return lesson.truth("temporary", n, o, x)
        restored = self.teach("invent", teacher=confirm, resume=original["checkpoint"])
        self.assertEqual(restored["private"], original["private"])
        self.assertEqual(restored["saved"], original["saved"])

    def test_check_revokes_three_complete_reviews_and_rebuilds_versions(self):
        original = self.teach("invent")
        revised = self.teach("invent", resume=original["checkpoint"], withdraw="check")
        fresh = self.teach("invent", withdraw="check")
        self.assertEqual(fresh["private"], revised["private"])
        self.assertEqual(fresh["saved"], revised["saved"])
        self.assertEqual(original["states"][:26], revised["states"][:26])
        self.assertEqual(original["private"]["b"], revised["private"]["b"])
        for frame in revised["events"][24:27]:
            self.assertFalse(frame["a"]["version"] or frame["a"]["outcome"] or frame["a"]["errors"])
            self.assertTrue(frame["b"]["version"])
        self.assertEqual(sum(bool(e["a"]["version"]) for e in revised["events"]), 27)
        self.assertTrue(revised["events"][27]["a"]["outcome"])

    def test_reject_stale_cross_mode_and_modified_private_receipts(self):
        run = self.teach("invent")
        for options in (dict(mode="fixed"), dict(mode="invent", setting="lasting"),
                        dict(mode="invent", rounds=31)):
            with self.assertRaises(ValueError):
                self.teach(**options, resume=run["checkpoint"])
        with self.assertRaises(ValueError):
            self.teach("invent", resume=run["saved"])
        events = deepcopy(run["events"][:24])
        events[12]["a"]["version"][0] += .2
        forged = lesson.ledger11i.seal(self.base, run["token"], events, run["states"][:25])
        for bogus in (forged, (forged[0], run["checkpoint"][1])):
            with self.assertRaises(ValueError):
                self.teach("invent", resume=bogus)
        self.base["heads"]["old_b"][0] += .1
        with self.assertRaises(ValueError):
            self.teach("invent", resume=run["checkpoint"])

    def test_only_selected_extra_answers_are_requested(self):
        rows, _ = lesson.material(77, "temporary", set(), lesson.ACTIVE, 4)
        for mode in ("active", "random", "quiet", "none"):
            calls = []

            def confirm(n, o, x):
                calls.append(x)
                return lesson.truth("temporary", n, o, x)
            log = self.teach(mode, rounds=4, teacher=confirm)["events"]
            expected = []
            for group, events in zip(rows, log, strict=True):
                for o in lesson.ROLES:
                    xs, tests, audit, pool = group[o]
                    query = events[o]["query"]
                    self.assertEqual(len(set(query)), 0 if mode == "none" else 2)
                    expected.extend(xs+[pool[i] for i in query]+tests+audit)
            self.assertEqual(calls, expected)

    def test_extra_answer_cannot_change_its_own_question(self):
        normal = self.teach("active")
        revised = self.teach("active", resume=normal["checkpoint"], withdraw="extra")
        fresh = self.teach("active", withdraw="extra")
        self.assertEqual(revised["events"][24]["a"]["query"], normal["events"][24]["a"]["query"])
        self.assertIsNone(revised["events"][24]["a"]["extra"][0])
        self.assertEqual(revised["private"], fresh["private"])
        self.assertEqual(revised["saved"], fresh["saved"])
        with self.assertRaises(ValueError):
            self.teach("trust", withdraw="extra")

    def test_indefinite_exclusion_is_confined_to_control(self):
        features = {"keep": (.1,), "learn": (.2,)}
        advice = {"raw": "keep", "judge": "learn"}
        record = ((0.,), features, advice, "raw", {"keep": .1, "learn": .2}, {})
        for mode in ("trust", "lock"):
            head = lesson.Head(self.base, mode, lesson.VERSION)
            loss = {"keep": .1, "learn": .7}
            for outcome in (loss, loss, {}, loss, loss):
                head.complete(record, outcome)
            self.assertFalse(head.banned)
            head.complete(record, loss)
            self.assertEqual(head.banned, {"judge"} if mode == "lock" else set())
            for _ in range(10):
                head.complete(record, {"keep": .9, "learn": 0.})
            selected = head.choose(record[4], {"keep": .5, "learn": .1}, features, (0.,))[2]
            self.assertEqual(selected, "judge" if mode == "trust" else "raw")

    def test_versions_can_outgrow_the_32_round_schedule(self):
        log = [e["a"] for e in self.teach("invent", rounds=38)["events"]]
        for n, event in enumerate(log, 1):
            names = [name for name in event["advice"] if name.startswith("v")]
            self.assertEqual(names, [f"v{i}" for i in range(1, n-2)])
        self.assertEqual(sum(bool(e["version"]) for e in log), 36)
        self.assertEqual(len(log[-1]["advice"]), 38)

    def test_no_indirect_recall_when_archive_is_unavailable(self):
        run = self.teach("forget", rounds=12)
        for group in run["events"]:
            for event in group.values():
                self.assertIsNone(event["source"])
                self.assertNotIn("memory", event["advice"])
                self.assertNotIn("recall", event["features"])
                self.assertNotIn("recall", event["test"])

    def test_scale_can_exceed_or_invert_control_without_rewriting_past(self):
        x = (.1,)
        free = lesson.Head(self.base, "scale", lesson.SCALE)
        fixed = lesson.Head(self.base, "bounded", lesson.SCALE)
        for sign in (-1, 1):
            evidence = [(x, [(.1, sign*.4)])]
            free.contrasts = fixed.contrasts = evidence
            self.assertAlmostEqual(free.factor(x), 2*sign)
            self.assertEqual(fixed.factor(x), 1 if sign > 0 else 0)
        log = [e["a"] for e in self.teach("scale", rounds=9)["events"]]
        self.assertTrue(all(e["scale"] == 0 for e in log[:6]))
        before = log[3]
        cx = tuple(before["context"])
        c = before["adjust"]
        d = log[5]["errors"]
        pairs = [(c[k]-c["raw"], d[k]-d["raw"]) for k in c if k != "raw"]
        self.assertAlmostEqual(log[6]["scale"],
                               lesson.trust11l.influence(tuple(log[6]["context"]), [(cx, pairs)]))
