import unittest
from itertools import permutations
import numpy as np

from vibeweights import partial11ju as ju
from partial11ju import offer


class Selection(unittest.TestCase):
    def test_hardest_negative_is_used(self):
        own = np.eye(3,dtype=np.int64)
        self.assertEqual(ju.threshold(own,np.array([[8,0,3],[2,9,1],[4,2,7]])),4)
        self.assertEqual(ju.threshold(own,np.ones_like(own)),1)

    def test_unknown_threshold_rejected(self):
        own = np.eye(3,dtype=np.int64)
        for t in (1.,None,False,2**49):
            with self.assertRaises(ValueError):
                ju.links(own,own,t)
        with self.assertRaises(ValueError):
            ju.calibrate(np.ones((3,3,7),dtype=int))

    def test_missing_directions(self):
        own = np.eye(3,dtype=np.int64)
        x = own.copy()
        x[0] = 0
        for t in (-1,0,1):
            rules = ju.links(own,x,t)
            for slots in rules.values():
                self.assertNotIn(0,slots)
            if t==1:
                self.assertEqual(rules['learned'].tolist(),[-1]*3)

    def test_global_assignment_before_rejection_can_hurt(self):
        own = np.eye(2,dtype=int)
        other = np.array([[10,6],[5,0]])
        p = ju.links(own,other,7)
        self.assertEqual(p['learned'].tolist(),[0,-1])
        self.assertEqual(p['late'].tolist(),[-1,-1])

    def test_partial_optimum_by_enumeration(self):
        rng = np.random.default_rng(42)
        for n in range(2,7):
            own = np.eye(n,dtype=int)
            bank = rng.integers(-20,21,size=(n,n))
            for limit in (-4,0,10,20):
                match = ju.links(own,bank,limit)['learned']
                chosen = [k for k in match if k>=0]
                self.assertEqual(len(chosen),len(set(chosen)))
                best = max(sum(max(0,int(bank[k,i])-limit) for i,k in enumerate(p))
                           for p in permutations(range(n)))
                self.assertEqual(sum(bank[k,i]-limit for i,k in enumerate(match) if k>=0),best)

    def test_identity_no_retained_foreign_weight(self):
        local = np.eye(4,dtype=np.int64)*7
        np.testing.assert_array_equal(ju.combine(local,[],[]),local)
        mapped = ju.combine(local,[local],[np.array([-1,1,-1,3])])
        np.testing.assert_array_equal(mapped[[0,2]],local[[0,2]])
        self.assertEqual(mapped[1,1],32768)
        np.testing.assert_array_equal(ju.combine(local,[local],[np.full(4,-1)]),local)

    def test_copy_and_restoration(self):
        rows = np.eye(4,dtype=int)*32768
        assignments = np.arange(4,dtype=int)
        np.testing.assert_array_equal(ju.combine(rows,[rows,rows],[assignments,assignments]),rows)
        with self.assertRaises(ValueError):
            ju.combine(rows,[rows],[np.zeros(4,dtype=int)])

    def test_null_slot_must_not_renormalize_a_local_row(self):
        own = ju.unit(np.array([[45,89],[0,1]]))
        with self.assertRaises(ValueError):
            ju.combine(own,[np.zeros_like(own)],[np.array([0,-1])])

    def test_foreign_only(self):
        a,b = np.eye(5,dtype=int),np.ones((2,5),dtype=int)
        rows,truth = offer(1,'clinc',0,'alien',a,b)
        self.assertFalse(rows[2:].any())
        self.assertEqual(truth.tolist(),[-1]*5)
