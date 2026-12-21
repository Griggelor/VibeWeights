"""Regression cases for separate answers under joint uncertainty."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

from vibeweights.ambiguity11c import Result, decisions, meanings, parse, resolve
from vibeweights.readiness10 import Invalid

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    import stories11c as lab
    from trial_preschool11 import WORLDS, lesson
finally:
    sys.path.pop(0)


TEXT = ("Anfang: Maus 6, Biene 3, Eule 2. Maus liegt unter dem Tuch. "
        "Schalter 1,0,0: Maus daxelt Eule. Maus heißt jetzt Wolf. "
        "Schalter 0,1,0: Biene mippt Eule. Wolf und Biene tauschen Schilder. "
        "Schalter 0,0,1: Biene wuselt Wolf. Wie hieß Biene zuerst? "
        "Wie viele Kugeln enthält Biene? Enthält Biene mehr Kugeln als Wolf?")


class ThreeSwitches(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.books = [lesson(i, roles)["taught"] for i, roles in enumerate(WORLDS)]
        cls.rules = meanings(cls.books[0], "room-0")

    def test_partial_agreement_and_labels(self):
        story = parse(TEXT)
        self.assertEqual(story.signals, ((1,0,0), (0,1,0), (0,0,1)))
        self.assertEqual(resolve(story, (None, None, None), self.rules), Result("Maus", None, True))
        self.assertEqual(resolve(story, (True, False, True), self.rules), Result("Maus", 6, True))
        close = parse(TEXT.replace("Maus 6", "Maus 5"))
        self.assertEqual(resolve(close, (False, None, True), self.rules), Result("Maus", 4, None))
        self.assertEqual(resolve(close, (False, False, True), self.rules), Result("Maus", 4, False))

    def test_consistent_meaning_across_events_after_withdrawal(self):
        # The two complementary operations each act on Maus once. Exactly
        # one of them hands a ball to Biene; mixing worlds would break this.
        text = TEXT.replace("Maus daxelt Eule", "Maus mippt Biene").replace(
            "Biene mippt Eule", "Wolf wuselt Biene").replace("Maus 6", "Maus 5")
        reduced = meanings(self.books[0].withdraw("lesson-1"), "room-0")
        self.assertEqual(len(reduced), 2)
        self.assertEqual(resolve(parse(text), (True, True, False), reduced),
                         Result("Maus", 3, False))

    def test_mixed_world_and_bad_switch(self):
        with self.assertRaises(Invalid):
            meanings(self.books[0], "room-1")
        for changed in ("Schalter 1,0,0: ", "Schalter nan,0,0: ", "", "Schalter 0: "):
            with self.assertRaises(Invalid):
                parse(TEXT.replace("Schalter 0,1,0: ", changed))
        with self.assertRaises(Invalid):
            parse(TEXT.replace("Wolf und Biene", "Maus und Biene"))
        with self.assertRaises(Invalid):
            resolve(parse(TEXT), (None, True, 1), self.rules)

    def test_thresholds(self):
        self.assertEqual(decisions((.3,.5,.7), True), (False,None,True))
        self.assertEqual(decisions((.3,.5,.7), False), (False,True,True))
        for bad in ((-1,0,0), (0,0,float("nan")), (0,0,1.1), (False,0,0), (.1,.2)):
            with self.assertRaises(Invalid):
                decisions(bad,True)

    def test_panel_and_independent_oracle(self):
        cases = lab.panel(1511)
        self.assertEqual(cases, lab.panel(1511))
        self.assertEqual(sum(c.target == 0 for c in cases), 32)
        probs = [(.1,.5,.9)]*64
        results = lab.evaluate(cases, probs, self.books)
        for row in results.values():
            self.assertEqual(row["total"],384)
            self.assertEqual(row["identity"],384)
            self.assertEqual(row["complete"],row["masked"]+row["strict"])
            self.assertEqual(row["correct"]+row["wrong"]+row["abstain"],768)
            for field in ("quantity", "more"):
                self.assertEqual(sum(row[field+"_"+k] for k in ("correct","wrong","abstain")),384)
        self.assertEqual(results["oracle"]["strict"],384)
        self.assertEqual(results["withdrawn_oracle"]["wrong"],0)
        self.assertGreater(results["withdrawn_oracle"]["abstain"],0)
        self.assertEqual(results["selective"]["uncertain"],384)
        self.assertEqual(results["hard"]["abstain"],0)
        self.assertGreater(results["selective"]["abstain"],0)
        self.assertLessEqual(results["selective"]["wrong"],results["hard"]["wrong"])
        self.assertLessEqual(results["withdrawn"]["wrong"],results["selective"]["wrong"])

    def test_signal_and_reference_mismatch_rejected(self):
        cases = lab.panel(1522)
        probs = [(.4,.6,.9)]*64
        for broken in (replace(cases[0], signals=cases[0].signals[::-1]),
                       replace(cases[0], initial=(99,98,97)), cases[1]):
            with self.assertRaises(ValueError):
                lab.evaluate([broken]+cases[1:], probs, self.books)
        with self.assertRaises(ValueError):
            lab.evaluate(cases, probs[:-1], self.books)
