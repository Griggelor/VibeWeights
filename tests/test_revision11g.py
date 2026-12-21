"""Private rehearsal and its causal controls."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

from vibeweights import revision11g as judge

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    from lesson11g import material
    from trial_revision11g import VERSION, course, match, one_world, validate
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


class RevisionTests(unittest.TestCase):
    def setUp(self):
        self.base = initial(312)
        self.base["heads"]["switch"] = [1.,0.,0.,0.,0.]
        self.data = material(312,"switch",set(),VERSION)

    def test_loss_and_ties(self):
        scores = judge.losses([[0,1],[1,0],[.5,.5]],[0,1])
        self.assertEqual(scores,[0.,1.,.25])
        self.assertEqual(judge.best(scores),0)
        self.assertEqual(judge.best([0.,1.e-14,0.]),1)
        self.assertEqual(judge.best([0.,1.,0.]),0)
        self.assertEqual(judge.best([1.,.8,.2]),2)
        for bad in ([0.,True,0.],[0.,float("nan"),1.],[0.,1.]):
            with self.assertRaises(ValueError):
                judge.best(bad)
        with self.assertRaises(ValueError):
            judge.losses([[0],[0],[0]],[True])

    def test_retracted_half_pair_never_contributes(self):
        history = [([1,2],[None,1]),([3,4],[0,1]),([5,6],[1,0])]
        self.assertEqual(judge.bank(history,"review"),([3,4,5,6],[0,1,1,0]))
        self.assertEqual(judge.bank(history,"recent"),([5,6],[1,0]))
        self.assertEqual(judge.bank(history,"shuffled"),([3,4,5,6],[1,0,0,1]))
        with self.assertRaises(ValueError):
            judge.bank(history+history,"review")

    def test_control_plan_is_per_head_and_charged_once(self):
        original = deepcopy(self.base)
        calls = []
        def ask(o,x):
            calls.append((o,x))
            return int(x[0]>x[1])
        def trial(method,**kw):
            calls.clear()
            run = course(self.base,312,"room","make_"+method,self.data,ask,**kw)
            self.assertEqual(len(calls),2*24*7)
            self.assertEqual(self.base,original)
            return run
        clean = trial("review")
        schedule = match(312,clean["events"])
        shuffled = trial("matched",plan=schedule)
        for o in ("a","b"):
            self.assertEqual(sorted(schedule[o]),sorted(e[o]["passes"] for e in clean["events"]))
            self.assertEqual(schedule[o],[e[o]["passes"] for e in shuffled["events"]])
        trial("twice")
        with self.assertRaises(ValueError):
            trial("once",plan=schedule)
        with self.assertRaises(ValueError):
            trial("twice",resume=clean["checkpoint"])

    def test_classroom_and_tampered_dose(self):
        row = one_world(self.base,312,"switch","near",self.data,None)
        validate(row)
        row["results"]["make_matched"]["histogram"] = [48,0,0]
        with self.assertRaises(ValueError):
            validate(row)
