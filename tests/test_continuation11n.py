from copy import deepcopy
import json
import unittest

from vibeweights.alignment11n import Binding, Suffix
from vibeweights.continuation11n import Pupil, advance
from vibeweights.curriculum11n import items, vocabulary, words
from vibeweights.development11m import Course
from vibeweights.meaning11m import evidence
from vibeweights.school10 import encode
from vibeweights.sequence11n import Dynamics, Sequence, event


class ContinuationTests(unittest.TestCase):
    def setUp(self):
        self.base = dict(shared=[[.2, -.3, .7, .1]], heads={"old": [1., 0.]})
        self.parent = Course(self.base, "prior")
        self.vocab = vocabulary(62)
        self.facts = {w: evidence("Lager", w, 10, 4, 2, sign, 0) for w, sign in self.vocab.items()}
        self.p = Pupil(self.parent, "course", "active", self.facts)
        self.rows = items(62, 0, "school", 125)
        self.groups = [(self.rows[10*i:10*i+10], self.rows[100:104]) for i in range(10)]
        word = words(self.rows[40][0])[0]
        self.conflict = evidence("Lager", word, 10, 4, 2, -self.vocab[word], 0)

    def test_conflict_and_delay(self):
        text = self.rows[40][0]
        self.p.facts["other"] = self.conflict
        self.p.refresh()
        self.assertIsNone(self.p.forecast(text))
        self.p.teach(self.rows[40])
        self.assertEqual(self.p.used, 0)
        self.p.resolve("other")
        self.assertEqual(self.p.used, 1)
        self.assertIsNotNone(self.p.forecast(text))

    def test_new_words_are_not_guessed(self):
        t = self.rows[2][0]
        self.assertIsNone(self.p.forecast(t.replace(words(t)[0], "blinzelt")))
        self.assertIsNone(self.p.forecast("nicht im sprachlichen Versuch"))

    def test_only_chosen_help_affects_model(self):
        changed = deepcopy(self.groups)
        for _, offers in changed:
            offer, y, z = offers[3]
            offers[3] = (offer, 1-y, 1-z)
        a = Pupil(self.parent, "course", "flat", self.facts)
        b = deepcopy(a)
        for p, groups in ((a, self.groups), (b, changed)):
            advance(p, groups, self.conflict, forced="1"*10)
        self.assertEqual(a.save(), b.save())

    def test_restore_and_followup_are_exact(self):
        original = self.parent.save()
        for row in self.rows[:80]:
            self.p.teach(row)
        restored = Pupil.restore(self.parent, "course", "active", *self.p.save())
        for row in self.rows[80:]:
            self.p.teach(row)
            restored.teach(row)
        self.assertEqual(self.p.save(), restored.save())
        self.assertEqual(self.parent.save(), original)

    def test_prior_identity_and_projection_cannot_be_substituted(self):
        payload, token = self.p.save()
        for key in ("parent", "identity", "arm", "projection", "facts", "methods", "heads"):
            changed = json.loads(payload)
            changed[key] = None
            with self.assertRaises(ValueError):
                Pupil.restore(self.parent, "course", "active", encode(changed), token)
        with self.assertRaises(ValueError):
            Pupil.restore(self.parent, "other", "active", payload, token)
        with self.assertRaises(AttributeError):
            self.p.projection = ()
        self.p._projection = ()
        with self.assertRaises(ValueError):
            self.p.save()

    def test_revocation_removes_dependent_work(self):
        start = self.p.save()
        advance(self.p, self.groups, self.conflict)
        revised = Pupil.restore(self.parent, "course", "active", *start)
        advance(revised, self.groups, self.conflict, omit=1)
        self.assertEqual(revised.used, 109)
        self.assertFalse(revised.pending)
        with self.assertRaises(ValueError):
            Pupil.restore(self.parent, "course", "active", self.p.save()[0], revised.save()[1])

    def test_masking_removes_effects_even_in_projection(self):
        row = items(62, 4, "exam", 1)[0][0]
        a = Binding(self.parent, "a", "blind", self.facts)
        b = Binding(self.parent, "b", "blind", {
            w: evidence("Lager", w, 10, 4, 2, -v, 0) for w, v in self.vocab.items()})
        self.assertEqual(a.inputs(row), b.inputs(row))
        self.assertNotIn("last_effect", a.inputs(row)[0])

    def test_suffix_and_binding_give_access_to_the_last_value(self):
        text = items(62, 4, "exam", 1)[0][0]
        for cls, key in [(Suffix, "end_number_0"), (Binding, "target")]:
            p = cls(self.parent, "station", "linked", self.facts)
            x = p.inputs(text)[0]
            self.assertEqual(x[key], x["number_6"])

    def test_prospective_fit_and_restart(self):
        p = Sequence(self.parent, "s", "linked", self.facts)
        cases = items(62, 3, "school", 250)
        for row in cases[:16]:
            p.teach(row)
        self.assertFalse(p.dynamics.enabled)
        for row in cases[16:]:
            p.teach(row)
        saved = p.save()
        restored = Sequence.restore(self.parent, "s", "linked", *saved)
        for text, _, _ in items(62, 4, "exam", 16):
            self.assertEqual(restored.alternatives(text), p.alternatives(text))
        self.assertEqual(saved, restored.save())
        with self.assertRaises(ValueError):
            p.teach(items(62, 4, "exam", 1)[0])
        self.assertEqual(saved, p.save())

    def test_learning_is_not_fixed_to_the_original_direction(self):
        d = Dynamics()
        for text, y, z in items(62, 3, "school", 350):
            d.observe(event(text, self.vocab), (1-y, 1-z), (0, 0))
        self.assertEqual(d.guards, [3])
        self.assertTrue(d.enabled)
        self.assertIsNone(d.predict(None))

    def test_arbitrary_structured_depth(self):
        d = Dynamics()
        d.guards = [0]
        d.options = [[[(1, 0, 0, 0, 0)], [(1, 0, 0, 1, 0)]]]
        episode = (5, [(5, 1, 2, None)]*200 + [(100, -1, 2, 4)], 4)
        self.assertEqual(d.predict(episode), (0, 1))
        self.assertEqual(d.predict(episode, carry=False), (1, 1))
