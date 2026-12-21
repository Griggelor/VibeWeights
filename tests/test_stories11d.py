"""Small labelled stories, blind head swaps, and the five PT11C scoring arms."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

from vibeweights.dual_story11d import parse
from vibeweights.readiness10 import Invalid

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    import stories11d as lab
    from trial_preschool11 import WORLDS, lesson
finally:
    sys.path.pop(0)


CASE = lab.Case(
    "Anfang: Mohn 5, Klee 4, Rose 1. Mohn liegt unter dem Tuch. "
    "Schalter A 1,0,0: Mohn daxelt Klee. Mohn heißt jetzt Lilie. "
    "Schalter B 0,0,1: Klee mippt Rose. Klee und Lilie tauschen Schilder. "
    "Schalter B 1,0,1: Klee wuselt Lilie. Wie hieß Klee zuerst? "
    "Wie viele Kugeln enthält Klee? Enthält Klee mehr Kugeln als Lilie?",
    ((1,0,0), (0,0,1), (1,0,1)), "Mohn", (5,4,1),
    ((0,1,0,0), (1,2,1,1), (0,1,2,2)), 0, 1, ("a","b","b"))


class DualStories(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.books = [lesson(i, roles)["taught"] for i, roles in enumerate(WORLDS)]

    def test_trace_both_worlds(self):
        near = lab.trace(CASE, (.5,.1,.9), self.books[0], "near")
        far = lab.trace(CASE, (.5,.1,.9), self.books[0], "far")
        self.assertEqual(near["exact_switches"], (True,False,True))
        self.assertEqual(far["exact_switches"], (True,True,False))
        self.assertEqual(near["expected"], dict(identity="Mohn", quantity=5, more=False))
        self.assertEqual(far["expected"], dict(identity="Mohn", quantity=6, more=True))
        self.assertEqual(near["answers"]["hard"], near["expected"])
        self.assertEqual(near["answers"]["selective"], dict(identity="Mohn", quantity=None, more=False))
        self.assertEqual(near["answers"]["withdrawn"], dict(identity="Mohn", quantity=None, more=None))
        self.assertEqual(near["answers"]["withdrawn_oracle"], dict(identity="Mohn", quantity=5, more=None))

    def test_owner_identity_is_mandatory(self):
        for marker in ("Schalter ", "Schalter C ", "Schalter a ", "Schalter A A ",
                       "Schalter B ", "Schalter A  "):
            with self.subTest(marker=marker), self.assertRaises(Invalid):
                parse(CASE.text.replace("Schalter A ", marker))
        self.assertEqual(parse(CASE.text).owners, CASE.owners)
        for altered in (replace(CASE, owners=("b","a","b")),
                        replace(CASE, signals=CASE.signals[::-1])):
            with self.assertRaises(ValueError):
                lab.trace(altered, (.1,.2,.3), self.books[0], "near")

    def test_no_default_world_or_head(self):
        for invalid in ("", "A", "B", "nearby", None):
            with self.assertRaises(ValueError):
                lab.truth("a", (0,0,1), invalid)
            with self.assertRaises(ValueError):
                lab.truth(invalid, (0,0,1), "near")
        with self.assertRaises(Invalid):
            lab.trace(CASE, (.1,.2,.3), self.books[1], "near")

    def test_switch_boundary(self):
        for world in ("near","far"):
            for head in ("a","b"):
                self.assertFalse(lab.truth(head, (0,0,0), world))
                for x,y,z in CASE.signals + ((.2,-.1,-.8),(.2,.3,-1.)):
                    a = 5*x - 7*y
                    val = 3*z+a if head=="a" else a-2*z if world=="near" else 3*z-a
                    self.assertEqual(lab.truth(head,(x,y,z),world), val>0)

    def test_panel_and_swapped_routing(self):
        cases = lab.panel(1531)
        self.assertEqual(cases, lab.panel(1531))
        self.assertEqual(len(set(c.owners for c in cases)),6)
        for j in range(3):
            self.assertEqual(sum(c.owners[j]=="a" for c in cases),32)
        for world in ("near","far"):
            def predictions(swapped):
                return [tuple(float(lab.truth({"a":"b","b":"a"}[o] if swapped else o, x, world))
                              for o,x in zip(c.owners,c.signals,strict=True)) for c in cases]
            perfect = lab.evaluate(cases, predictions(False), self.books, world)
            crossed = lab.evaluate(cases, predictions(True), self.books, world)
            self.assertEqual(perfect["hard"]["strict"],384)
            self.assertEqual(perfect["withdrawn_oracle"]["wrong"],0)
            self.assertGreater(perfect["withdrawn"]["abstain"],0)
            self.assertLess(crossed["hard"]["strict"],384)
            self.assertEqual(crossed["oracle"],perfect["oracle"])
            for row in crossed.values():
                self.assertEqual(row["correct"]+row["wrong"]+row["abstain"],768)
                self.assertEqual(row["complete"],row["strict"]+row["masked"])

    def test_missing_and_stale_signal_rejected(self):
        cases = lab.panel(1532)
        with self.assertRaises(ValueError):
            lab.evaluate(cases, [(.1,.2,.3)]*63, self.books, "far")
        with self.assertRaises(ValueError):
            lab.evaluate(cases[::-1], [(.1,.2,.3)]*64, self.books, "far")
        with self.assertRaises(ValueError):
            lab.evaluate(cases, [(.1,float("nan"),.3)]*64, self.books, "near")
