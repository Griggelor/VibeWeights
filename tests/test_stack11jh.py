import unittest
from dataclasses import replace
import numpy as np
from vibeweights import stack11jh as s
import stack11jh as app


class Composition(unittest.TestCase):
    def setUp(self):
        self.x=np.array([[1,4],[2,1],[9,9],[-1,-1]],dtype=np.int64)
        self.y=np.array([0,1,1,0])
        self.base=s.head(np.array([[1,2,-3],[4,2,1],[7,2,0]]))
        self.z=s.augment(self.x)@s.bank(self.base).T

    def test_exact_on_new_rows(self):
        f=s.fit(self.z,self.y,2,10)
        exam=s.augment(np.random.default_rng(42).integers(-100,100,(128,2)))
        target=f.apply(exam@s.bank(self.base).T)
        result=f.fold(self.base)
        self.assertTrue(np.array_equal(target,exam@s.bank(result).T))
        for x,t in zip(exam,target,strict=True):
            self.assertListEqual(t.tolist(),[result.score(str(i),tuple(x.tolist())) for i in range(2)])

    def test_constant_and_center(self):
        # score = 2*(3*z0-5) - 7*(3*z1+1)
        f=s.Layer(s.head(np.array([[2,-7]])),(5,-1),3)
        m=s.head(np.array([[1,-2,3],[-1,0,4]]))
        self.assertEqual(s.bank(f.fold(m)).tolist(),[[27,-12,-83]])
        self.assertEqual(s.bank(f.fold()).tolist(),[[6,-21,-17]])

    def test_permutation(self):
        p=[2,0,1]
        a=s.fit(self.z,self.y,2,1).fold(self.base)
        b=s.fit(self.z[:,p],self.y,2,1).fold(s.head(s.bank(self.base)[p]))
        self.assertEqual(a.pack(),b.pack())

    def test_local_fit_and_class_reversal(self):
        f=s.fit(self.x,self.y,2,1)
        self.assertTrue(np.array_equal(s.bank(f.fold())[::-1],s.bank(s.fit(self.x,1-self.y,2,1).fold())))
        self.assertTrue(np.array_equal(f.apply(self.x),s.augment(self.x)@s.bank(f.fold()).T))

    def test_invalid_integer_path(self):
        for a in (np.array([[True]]),np.ones((2,2)),np.array([],dtype=int),np.array([[-2**63]])):
            with self.assertRaises(ValueError):
                s.integer_matrix(a)
        with self.assertRaises(ValueError):
            s.product(self.x,self.x)
        with self.assertRaises(ArithmeticError):
            s.product(np.array([[2**62]]),np.array([[2]]))

    def test_no_hidden_overflow(self):
        f=s.Layer(s.head(np.array([[2**62]])),(1,),2)
        with self.assertRaises(ArithmeticError):
            f.fold()
        with self.assertRaises(ArithmeticError):
            f.apply(np.array([[2**62]]))
        with self.assertRaises(ArithmeticError):
            s.fit(np.array([[2**62],[1]]),np.array([0,1]),2,1)

    def test_invalid_fit(self):
        for x,y in ((self.x,self.y*0),(self.x,self.y+1),(self.x,self.y[:-1]),
                    (self.x*0,self.y),(self.x,self.y.astype(float))):
            with self.assertRaises(ValueError):
                s.fit(x,y,2,1)
        with self.assertRaises(ValueError):
            s.fit(self.x,self.y,2,1).fold(self.base)
        with self.assertRaises(ValueError):
            replace(s.fit(self.x,self.y,2,1),totals=(1,))

    def test_isolated_compact_export(self):
        x=np.tile(self.x,(5,1))
        x[:,0]+=np.arange(len(x))
        y=np.arange(len(x))%10
        m=s.fit(x,y,10,1).fold()
        test=s.augment(self.x)
        self.assertTrue(np.array_equal(app.isolated((m,),test)[0],test@s.bank(m).T))

    def test_before_feedback(self):
        pair=s.head(np.tile(np.array([[1,2,-3]]),(45,1)))
        seen=[]
        def outcome(p):
            seen.append(p.tolist())
            return np.arange(10)
        x=s.augment(np.arange(20).reshape(10,2))
        m=app.fold(pair,x,outcome,x)
        self.assertEqual(len(seen),1)
        self.assertEqual(seen[0],[9]+[0]*9)
        self.assertEqual(s.bank(m).shape,(10,3))
