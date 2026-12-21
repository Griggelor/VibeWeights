"""Private assessment memory and isolation from practice labels."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

from vibeweights.memory11g import choose, reduction

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    from lesson11g import material
    from trial_memory11g import VERSION, review, one_world, validate
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.base = initial(312)
        self.base["heads"]["switch"] = [1.,0.,0.,0.,0.]

    def test_equal_cost_and_damping(self):
        self.assertEqual(reduction([0.,1.],[1.,0.],[1,0]),(1/9,1.))
        for args in (([0.],[1.],[1]),([0.,1.],[1.,0.],[1,True]),
                     ([0.,float("nan")],[1.,0.],[0,1]),([0.],[1.],[0,1])):
            with self.assertRaises(ValueError):
                reduction(*args)

    def test_local_has_no_peer_choice(self):
        order = ("mix","make","peer","own")
        past = []
        for n in range(1,25):
            s = choose("local",past,order)
            self.assertIn(s,("own","make"))
            if n in (1,2,5,10,15,20):
                self.assertEqual(s,"make" if n in (1,5,15) else "own")
            past.append((s,1 if s=="own" else 0))
        with self.assertRaises(ValueError):
            choose("local",[("mix",1)],order)

    def test_withdrawal_removes_both_members_permanently(self):
        head = (self.base["heads"]["switch"],[0.]*4)
        after = ([1.,0.,0.,0.,.1],[0.]*4)
        pair = ([(.2,0.,0.,1.),(-.4,.1,.3,1.)],[0,1])
        deleted = ([(0.,0.,0.,1.),(0.,-.9,0.,1.)],[None,0])
        def score(history):
            return review(self.base,head,after,history,"memory")
        self.assertIsNone(score([pair,deleted]))
        self.assertEqual(score([deleted,pair]),score([pair]))

    def test_trial_and_forbidden_peer(self):
        base = deepcopy(self.base)
        row = one_world(base,312,"shared","near",material(312,"shared",set(),VERSION),None)
        self.assertEqual(self.base,base)
        validate(row)
        row["results"]["local"]["usage"] = [23,1,0,24]
        with self.assertRaises(ValueError):
            validate(row)
