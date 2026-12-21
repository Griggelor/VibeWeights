"""Integration boundaries between a learner, its supervisor and a future exam."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    from lesson11g import material, course, cost, teach
    from trial_progress11g import one_world, validate
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


class ClassroomTests(unittest.TestCase):
    def setUp(self):
        self.base = initial(312)
        self.base["heads"]["switch"] = [1.,0.,0.,0.,0.]
        self.seed = 312
        self.data = material(self.seed,"split",set())

    def test_infeasible_and_outage_are_both_paid_but_not_taught(self):
        head = (self.base["heads"]["switch"],[0.]*4)
        event = dict(points=[(1.,1.,1.,1.)]+[(i/10.,-.5,0.,1.) for i in range(5)])
        probes = [(0.,0.,-.1,1.),(0.,0.,-.2,1.)]
        queried = []
        def ask(o,x):
            queried.append(x)
            return 0
        teach(self.base,head,event,probes,1,ask,"a",1,None)
        self.assertEqual(queried,event["points"][2:]+probes)
        self.assertEqual(event["labels"],[None,None,0,0,0,0])
        with self.assertRaises(ValueError):
            teach(self.base,head,event,probes,1,lambda o,x: True,"a",1,None)

    def test_no_current_check_can_pick_its_own_practice(self):
        def run(flip):
            checks = set(self.data[0][8][1]["a"])
            def confirm(o,x):
                return int((x[0]>0) ^ (flip and x in checks))
            return course(self.base,self.seed,"context","progress",self.data,confirm)
        original,changed = run(False),run(True)
        self.assertEqual(original["states"][:10],changed["states"][:10])
        self.assertEqual(original["events"][:8],changed["events"][:8])
        self.assertNotEqual(original["events"][8]["a"]["gain"],changed["events"][8]["a"]["gain"])
        self.assertEqual(original["heads"]["b"],changed["heads"]["b"])
        broken = deepcopy(original["events"])
        broken[0]["a"]["labels"] = [1]*6
        with self.assertRaises(ValueError):
            cost(broken,self.data[0])

    def test_all_methods_and_receipt_probes(self):
        original = deepcopy(self.base)
        row = one_world(self.base,self.seed,"split","near",self.data,None)
        validate(row)
        self.assertEqual(self.base,original)
        self.assertEqual(row["checks"],10)
        self.assertEqual(row["results"]["own"]["cost"],[240,48,0])
        row["results"]["own"]["usage"] = [47,1,0,0]
        with self.assertRaises(ValueError):
            validate(row)
