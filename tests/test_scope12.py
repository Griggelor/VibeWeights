"""Private residual learning, independent of the experiment's case generator."""
import json
import unittest

from vibeweights import explore12 as e
from vibeweights.scope12 import Apprentice, Model, Patch, choose, fit


def lesson():
    student = Apprentice(e.seed()[1])
    for v, s in ((49, 3), (50, 2), (64, 4), (90, 5)):
        student.offer((v, s), v*s - (3*s if v >= 50 else 0))
    return student


class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.parent = e.seed()[1]

    def test_signed_interval_and_rate_generalize_on_either_axis(self):
        for axis in (0, 1):
            for mode in ("flat", "rate"):
                def example(v, s):
                    x = (v, s) if axis == 0 else (s, v)
                    y = (17 if mode == "flat" else -3*s) if 57 <= v <= 81 else 0
                    return x, y
                rows = [example(v, s) for v, s in ((56, 3), (57, 2), (81, 5), (82, 4))]
                for history in (rows, rows[::-1]):
                    expert = fit(history, 32, 128)
                    self.assertEqual(expert.mode, mode)
                    for v in range(32, 129):
                        x, y = example(v, 21)
                        self.assertEqual(expert.delta(x), y)

    def test_bulk_steps_and_unseen_multiples(self):
        expert = fit([((4, 39), 0), ((2, 40), -6), ((5, 80), -30),
                      ((3, 125), -27)], 32, 256)
        self.assertEqual(expert, Patch(1, "bulk", -3, 40, 256))
        for v in range(1, 257):
            self.assertEqual(expert.delta((31, v)), -93*(v//40))

    def test_outlier_requires_independent_support(self):
        rows = [((40, 2), 8), ((61, 3), 8), ((73, 4), 8)]
        noise = [((52, 5), 117)]
        for weak in (rows[:1], rows[:2]+noise, [((40, 3), 8), ((41, 3), 8)],
                     [((43, 2), 8), ((43, 3), 8)], rows+noise+[((63, 2), 95)]):
            self.assertIsNone(fit(weak, 32, 128))
        self.assertEqual(fit(rows+noise, 32, 128).delta((52, 18)), 8)

    def test_protected_square_and_reach_survive_reload(self):
        for axis in (0, 1):
            model = Model(e.digest(self.parent), 32, 128, Patch(axis, "flat", 7, 33, 128))
            restored = Model.load(model.dump(), self.parent)
            for x in range(1, 33):
                for y in range(1, 33):
                    self.assertEqual(restored.predict(self.parent, (x, y)), x*y)
            for point in ((128, 128), (33, 33), (129, 128), (128, 129)):
                a, b = point
                expected = a*b + (7 if max(point) <= 128 else 0)
                self.assertEqual(restored.predict(self.parent, point), expected)

    def test_probes_and_reviews_do_not_reuse_inputs(self):
        for focus in (True, False):
            student = Apprentice(self.parent)
            seen = set()
            for limit in (32, 128, 512, 1024, 2048, 4096):
                for _ in range(4):
                    x = choose(limit, student.history, student.blocked, focus=focus)
                    self.assertNotIn(x, seen)
                    seen.add(x)
                    a, b = x
                    student.offer(x, a*b + (9 if b >= 70 else 0))
                before = student.history
                votes = student.propose(limit)
                self.assertEqual(len(votes), 2)
                for token, x, prediction in votes:
                    self.assertNotIn(x, seen)
                    seen.add(x)
                    a, b = x
                    self.assertIn(min(x), range(2, 6))
                    self.assertTrue(6 <= max(x) <= limit)
                    student.reply(token, prediction == a*b + (9 if b >= 70 else 0))
                self.assertEqual(student.history, before)
                self.assertEqual(student.blocked, seen)
            self.assertEqual(len(seen), 36)

    def test_review_can_use_unsampled_part_of_expert_range(self):
        for bounded in (False, True):
            with self.subTest(bounded=bounded):
                student = Apprentice(self.parent)
                for v in (33, 34):
                    for s in range(2, 6):
                        student.offer((v, s), v*s + 1)
                if bounded:
                    student.offer((45, 2), 90)
                used = student.blocked
                votes = student.propose(128)
                self.assertEqual(len({x for _, x, _ in votes} - used), 2)
                self.assertTrue(any(y == a*b+1 for _, (a, b), y in votes))

    def test_review_is_atomic_and_bound_to_student_and_revision(self):
        student, other = lesson(), lesson()
        old = student.model
        a, b = (row[0] for row in student.propose(128))
        foreign = other.propose(128)[0][0]
        self.assertIsNone(student.reply(b, True))
        self.assertEqual(student.model, old)
        for token, bit in ((b, False), (foreign, True), (a, 1)):
            with self.assertRaises(ValueError):
                student.reply(token, bit)
        with self.assertRaises(ValueError):
            student.offer((5, 127), 635)
        with self.assertRaises(ValueError):
            student.propose(128)
        self.assertIs(student.reply(a, True), True)
        self.assertEqual(student.model.predict(self.parent, (72, 19)), 69*19)
        self.assertEqual(other.model, old)
        with self.assertRaises(ValueError):
            student.propose(128)
        student.offer((173, 2), 340)
        student.propose(256)
        with self.assertRaises(ValueError):
            student.reply(a, True)

    def test_negative_or_missing_vote_keeps_prior_revision(self):
        for bit in (None, False):
            student = lesson()
            for token, _, _ in student.propose(128):
                student.reply(token, True)
            old = student.model.dump()
            student.offer((180, 3), 531)
            a, b = student.propose(256)
            self.assertIsNone(student.reply(a[0], bit))
            with self.assertRaises(ValueError):
                student.reply(a[0], True)
            self.assertIs(student.reply(b[0], True), False)
            self.assertEqual(student.model.dump(), old)
            self.assertEqual(student.model.predict(self.parent, (180, 6)), 1080)

    def test_unsupported_new_shape_cannot_erase_prior_expert(self):
        student = lesson()
        for token, _, _ in student.propose(128):
            student.reply(token, True)
        old = student.model
        student.offer((200, 3), 607)
        student.offer((201, 5), 1016)
        a, b = student.propose(256)
        student.reply(a[0], True)
        self.assertIs(student.reply(b[0], True), False)
        self.assertEqual(student.model, old)

    def test_invalid_inputs_are_rejected_without_state_change(self):
        student = lesson()
        old = student.history, student.blocked
        for x, y in (((49, 3), 147), ((7, 9), 63), ((2, 3), 6), ((True, 7), 7),
                     ((4, 10**12), 1), ((3, 7), False), ((5, 11), 55.0), ((3,), 4)):
            with self.assertRaises(ValueError):
                student.offer(x, y)
        with self.assertRaises(ValueError):
            student.propose(89)
        self.assertEqual((student.history, student.blocked), old)

    def test_checkpoint_rejects_bad_schema_scope_and_parent(self):
        student = lesson()
        for token, _, _ in student.propose(128):
            student.reply(token, True)
        raw = student.model.dump()
        self.assertEqual(set(json.loads(raw)["model"]), {"parent_id", "protected", "reach", "expert"})
        with self.assertRaises(ValueError):
            Model.load(raw, e.seed()[0])
        with self.assertRaises(ValueError):
            student.model.predict(e.seed()[0], (77, 12))
        with self.assertRaises(ValueError):
            Model.load(raw.replace(b'"weight":-3', b'"weight":-4'), self.parent)
        for field, value in (("low", 32), ("high", 129), ("axis", True), ("mode", "other"),
                             ("weight", 0), ("weight", 3.5), ("history", [])):
            obj = json.loads(raw)
            obj["model"]["expert"][field] = value
            obj["checksum"] = e.digest(obj["model"])
            with self.assertRaises(ValueError):
                Model.load(e.encode(obj), self.parent)

    def test_invalid_parent_rejected_at_entry_and_reload(self):
        for bad in (None, e.seed()[2], ["number", "sum", [0]]):
            with self.assertRaises(ValueError):
                Apprentice(bad)
            with self.assertRaises(ValueError):
                Model.load(Model(e.digest(bad), 32, 32).dump(), bad)

    def test_validation_can_use_other_half_of_band(self):
        a = Apprentice(self.parent)
        for v in (33,34):
            for q in (2,3,4,5):
                a.offer((v,q),v*q+1)
        a.offer((45,2),90)
        questions = a.propose(128)
        self.assertIn(questions[0][1][0],range(35,40))
