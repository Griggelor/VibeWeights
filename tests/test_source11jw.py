from math import isqrt
import unittest
import numpy as np

from vibeweights.source11jw import accept,background
from guard11jw import offer


class Evidence(unittest.TestCase):
    def test_strict_boundary(self):
        self.assertFalse(accept('adaptive',102,150,150,180))
        self.assertTrue(accept('adaptive',103,150,150,180))

    def test_exact_rule(self):
        for size in (2,7,77,150):
            for bad in range(2*size+1):
                minimum = (bad+isqrt(4*bad*(2*size-bad)//size))//2+1
                for count in range(size+1):
                    self.assertEqual(accept('adaptive',count,size,size,bad),count>=minimum)

    def test_declared_and_present(self):
        self.assertFalse(accept('quarter',3,4,40,0))
        self.assertTrue(accept('present',3,4,40,0))
        self.assertFalse(accept('present',0,0,40,0))
        self.assertTrue(accept('quarter',10,20,40,0))

    def test_invalid_claims(self):
        for args in [(1,0,2,0),(0,3,2,0),(1,2,2,5),(False,2,2,2)]:
            with self.assertRaises(ValueError):
                accept('quarter',*args)
        with self.assertRaises(ValueError):
            accept('cheat',0,0,2,0)

    def test_negatives(self):
        a = np.eye(4,dtype=np.int64)
        self.assertEqual(background(a,a),(0,0))
        self.assertEqual(background(a,np.ones_like(a)),(1,0))

    def test_sparse_orders(self):
        for n,m in ((77,150),(150,77)):
            for mode,count in (('one',1),('tenth',n//10)):
                rows,reverse = offer(1,'lab',0,mode,np.eye(n,dtype=int),np.full((m,n),2))
                self.assertEqual((reverse>=0).sum(),count)
                self.assertEqual(rows.any(axis=1).sum(),min(n,count+m))
                for i in np.flatnonzero(reverse>=0):
                    self.assertEqual(rows[reverse[i],i],1)
