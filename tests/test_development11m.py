from copy import deepcopy
import json
import unittest

from vibeweights.development11m import ACTIONS, Course, follow
from vibeweights.meaning11m import evidence, question
from vibeweights.school10 import digest, encode


def block(name):
    def item(word, y):
        return [question("See", 5, 6, [(word, 2)]), y]
    return dict(source=name, facts=[evidence("Wald", "regnet", 3, 5, 1, 2, 0),
                                   evidence("Wald", "fließt", 4, 4, 1, -1, 1)],
                offers={"a": item("regnet", [0, 1]), "b": item("fließt", [1, 0])},
                rows=[item("fließt", [1, 0]), item("regnet", [0, 1])])


def append(c, b):
    return c.commit(b, parent=c.receipt, approved=digest(b))


class Safety(unittest.TestCase):
    def setUp(self):
        self.base = dict(shared=[[.2, -.3, .7, .1]], heads={"old": [1., 0.]})
        self.course = Course(self.base, "school")
        self.block = block("one")
        append(self.course, self.block)

    def test_receipt_requires_complete_state(self):
        c = self.course
        saved, stamp = c.save(), c.receipt
        self.assertEqual(Course.restore(self.base, "school", "long", saved, stamp).save(), saved)
        altered = deepcopy(self.base)
        altered["shared"][0][0] += .2
        for base, school, mode in [(altered, "school", "long"), (self.base, "foreign", "long"),
                                   (self.base, "school", "short")]:
            with self.assertRaises(ValueError):
                Course.restore(base, school, mode, saved, stamp)
        for k in (4, 5, 6):
            changed = json.loads(saved)
            changed[k] = []
            with self.assertRaises(ValueError):
                Course.restore(self.base, "school", "long", encode(changed), stamp)
        append(c, block("two"))
        with self.assertRaises(ValueError):
            Course.restore(self.base, "school", "long", saved, c.receipt)

    def test_projection_and_core(self):
        c = self.course
        frozen = c.pupil.projection
        self.base["shared"][0][0] = 50
        self.assertEqual(c.pupil.projection, frozen)
        with self.assertRaises(AttributeError):
            c.pupil.projection = ()
        c.pupil._projection = ()
        with self.assertRaises(ValueError):
            c.save()
        with self.assertRaises(ValueError):
            append(c, block("two"))

    def test_atomicity(self):
        c = self.course
        saved = c.save()
        bad = block("two")
        bad["rows"][-1][1] = [False, 1]
        invalid = block("three")
        invalid["facts"].append("kaputt")
        for value in (bad, invalid, self.block):
            with self.assertRaises(ValueError):
                append(c, value)
            self.assertEqual(c.save(), saved)
        with self.assertRaises(ValueError):
            c.commit(block("two"), parent=c.receipt, approved=digest(self.block))
        with self.assertRaises(ValueError):
            c.commit(block("two"), parent="old", approved=digest(block("two")))
        self.assertEqual(c.save(), saved)

    def test_choice_precedes_answer_and_paths_are_isolated(self):
        c = self.course
        alternate = Course(self.base, "school")
        append(alternate, self.block)
        b = block("two")
        append(c, b)
        b["rows"][-1][1] = [1, 0]
        append(alternate, b)
        a, d = c.history[-1], alternate.history[-1]
        self.assertEqual((a["choice"], a["first"]), (d["choice"], d["first"]))
        self.assertNotEqual(a["later"], d["later"])
        saved = c.save()
        for option in ACTIONS:
            pupil, _, _ = follow(c.pupil, option, b)
            self.assertIsNot(pupil, c.pupil)
        self.assertEqual(saved, c.save())

    def test_rebuild_derived_state_and_revoked_offer(self):
        c = self.course
        append(c, block("two"))
        for field, index in (("offers", "a"), ("rows", 0), ("facts", 0)):
            revised = c.withdraw(self.base, "one", field, index, parent=c.receipt)
            expected = Course(self.base, "school")
            changed = block("one")
            del changed[field][index]
            append(expected, changed)
            append(expected, block("two"))
            self.assertEqual(revised.save(), expected.save())
            with self.assertRaises(ValueError):
                Course.restore(self.base, "school", "long", c.save(), revised.receipt)
            if field == "offers":
                self.assertNotIn("a1", revised.history[0]["later"])
        with self.assertRaises(ValueError):
            c.withdraw(self.base, "one", "facts", -1, parent=c.receipt)

    def test_conflict_requires_abstention_and_recovery(self):
        c = self.course
        b = block("two")
        b["facts"].append(evidence("Wald", "regnet", 2, 2, 1, 1, 0))
        append(c, b)
        text = b["offers"]["a"][0]
        self.assertIsNone(c.pupil.forecast(text))
        self.assertIsNone(c.pupil.words.predict(text))
        repaired = c.withdraw(self.base, "two", "facts", 2, parent=c.receipt)
        self.assertIsNotNone(repaired.pupil.forecast(text))
        self.assertEqual(repaired.pupil.words.predict(text), (9, 6))
