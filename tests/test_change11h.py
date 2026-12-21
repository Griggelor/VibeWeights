"""Integration boundaries for a changing private classroom."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    from lesson11h import material, course, truth, consult
    from trial_change11h import one_setting, validate
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


class ChangeTests(unittest.TestCase):
    def setUp(self):
        self.base = initial(312)
        self.base["heads"]["switch"] = [1.,0.,0.,0.,0.]
        self.seed = 312

    def test_interventions_are_distinct(self):
        x = (.1,.1,-.3,1.)
        for n in (16,17,24,25,32):
            a = truth("stable",n,"a",x)
            self.assertEqual(truth("return",n,"a",x),a ^ (17<=n<=24))
            self.assertEqual(truth("both",n,"a",x),a ^ (n>=17))
            self.assertEqual(truth("noise",n,"a",x),a)
            self.assertEqual(truth("menu",n,"a",x),a)
            self.assertEqual(truth("both",n,"b",x),truth("stable",n,"b",x))

    def test_budget_and_withdrawal(self):
        xs = [(i/10.,-.5,0.,1.) for i in range(7)]
        calls = []
        def confirm(x):
            calls.append(x)
            return 0
        args = (xs[:5],xs[5:],1,[1,5],2,"adaptive",lambda x:[0.]*7,confirm)
        e,batch = consult(*args,False)
        self.assertEqual(len(calls),7)
        self.assertEqual((e["index"],e["second"]),(2,0))
        self.assertEqual(len(batch),4)
        self.assertEqual(e["error"],.5)
        calls.clear()
        e,batch = consult(*args,True)
        self.assertEqual((len(calls),len(batch)),(6,3))
        self.assertNotIn(xs[2],[x for x,y in batch])

    def test_host_can_fund_more_rounds_and_candidates(self):
        original = deepcopy(self.base)
        rows,_ = material(self.seed,"menu",set(),rounds=37)
        run = course(self.base,self.seed,"context","adaptive",rows,
                     lambda n,o,x:truth("menu",n,o,x),passes=5)
        self.assertEqual(len(run["events"]),37)
        self.assertEqual(len(run["trials"][-1]["a"]),6)
        self.assertEqual(self.base,original)
        with self.assertRaises(ValueError):
            course(self.base,self.seed,"context","adaptive",rows,lambda n,o,x:1,
                   resume=run["checkpoint"],passes=2)

    def test_sealed_replay_and_methods(self):
        original = deepcopy(self.base)
        row = one_setting(self.base,self.seed,"both",*material(self.seed,"both",set()),None)
        validate(row,"both")
        self.assertEqual(self.base,original)
        row["results"]["adaptive"]["detected"] = 21
        with self.assertRaises(ValueError):
            validate(row,"both")
