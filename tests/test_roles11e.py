"""Anonymous roles, genuine partial answers and matched question budgets."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

from vibeweights.ambiguity11c import Result
from vibeweights.role11e import (CODES, HEADS, ROUTES, Record, combine, histories,
                                infer, read, select)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    import roles11e as lab
    from trial_preschool11 import WORLDS, lesson
finally:
    sys.path.pop(0)


def records(p=.95):
    return [Record(c, (i/16., 0., 0., 1.), (p,0.), c == CODES[0])
            for i,c in enumerate(CODES*8)]


class AnonymousRoles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.books = [lesson(i, roles)["taught"] for i, roles in enumerate(WORLDS)]

    def test_require_two_independent_per_code_votes(self):
        rows = records()
        self.assertEqual(infer(rows), (HEADS,))
        self.assertEqual(infer([replace(r,confirmed=not r.confirmed) for r in rows]),
                         (HEADS[::-1],))
        self.assertEqual(infer([replace(r,confirmed=True) for r in rows]), ROUTES)
        self.assertEqual(infer([]), ROUTES)
        for code in CODES:
            self.assertEqual(infer([r for r in rows if r.code != code]), ROUTES)
        self.assertEqual(infer(rows[1:]), ROUTES)
        self.assertEqual(infer(rows+[rows[0]]), ROUTES)
        self.assertEqual(infer(rows+[replace(rows[0],confirmed=False)]), ROUTES)

    def test_margin_and_malformed_evidence(self):
        self.assertEqual(infer(records(.1)), ROUTES)
        self.assertEqual(infer(records(.1001)), (HEADS,))
        rows = records()
        for bad in (dict(code="A"),dict(scores=(True,False)),dict(confirmed=1),
                    dict(x=(0,0,0,0)),dict(scores=(.4,float("nan")))):
            with self.assertRaises(ValueError):
                infer([replace(rows[0],**bad)] + rows[1:])

    def test_selection_has_no_labels(self):
        pairs = [(.5,.5)]*24+[(.1,.9)]*8
        self.assertEqual(select(pairs,"active"), tuple(range(24,32)))
        self.assertEqual(select(pairs,"random"), tuple(range(8)))
        self.assertEqual(select([(.5,.5)]*32,"active"), tuple(range(8)))
        with self.assertRaises(ValueError):
            select(pairs[:31],"active")

    def test_coherent_history_and_independent_fields(self):
        bits = histories(("Lum","Nef","Lum"),[(0.,1.)]*3)
        self.assertEqual(bits[HEADS], (True,False,True))
        self.assertEqual(bits[HEADS[::-1]], (False,True,False))
        pair = {HEADS:Result("Nora",6,True), HEADS[::-1]:Result("Nora",7,True)}
        self.assertEqual(combine(pair, ROUTES), Result("Nora",None,True))
        pair[HEADS[::-1]] = Result("Nora",6,False)
        self.assertEqual(combine(pair, ROUTES), Result("Nora",6,None))
        self.assertEqual(combine(pair, (HEADS,)), Result("Nora",6,True))
        self.assertRaises(ValueError,read,"Schalter A 1,0,0: Klee daxelt Mohn.")

    def test_budget_and_reference(self):
        touched = []
        def estimate(head,x):
            touched.append((head,x))
            a,b,c,bias = x
            return float((5*a-7*b if head=="a" else 7*b-5*a)+3*c > 0)

        blocked = set()
        stats = lab.exam(1581, "far", estimate, self.books, blocked)
        self.assertEqual(len(touched), 640)
        self.assertEqual(len(blocked), 256)
        self.assertEqual({x for _,x in touched}, blocked)
        self.assertEqual(stats["routing"]["active"]["correct"], 2)
        self.assertEqual(stats["totals"]["known"]["complete"],768)
        self.assertEqual(stats["totals"]["active"], stats["totals"]["known"])
        self.assertLess(stats["totals"]["swapped"]["complete"],768)
        for arm in ("unknown","conflict","withdrawn"):
            self.assertEqual(stats["routing"][arm]["open"],2)
            self.assertEqual(stats["totals"][arm]["wrong"],0)
            self.assertGreater(stats["totals"][arm]["abstain"],0)
        for row in stats["totals"].values():
            self.assertEqual(row["correct"]+row["wrong"]+row["abstain"],1536)
        with self.assertRaises(ValueError):
            lab.exam(1581, "far", estimate, self.books, blocked)
        self.assertEqual(len(touched),640)

    def test_identical_heads_allow_consensus_without_claiming_roles(self):
        stats = lab.exam(1582,"near",lambda head,x: .6,self.books,set())
        for arm in ("active","random"):
            self.assertEqual(stats["routing"][arm]["open"],2)
            self.assertEqual(stats["totals"][arm]["abstain"],0)
            self.assertEqual(stats["totals"][arm],stats["totals"]["unknown"])
