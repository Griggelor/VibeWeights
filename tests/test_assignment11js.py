from itertools import permutations
import unittest
import numpy as np

from vibeweights import assignment11js as align
from vibeweights.intent11jo import ridge
from banking11js import layout


class Statistics(unittest.TestCase):
    def setUp(self):
        self.x = np.arange(1,13).reshape(2,2,3)
        self.a = align.statistics(self.x)

    def test_broadcast_rejected(self):
        b = align.statistics(np.ones((1,1,1),dtype=np.int64))
        for parts in ([self.a,b],[b,self.a]):
            with self.assertRaises(ValueError):
                align.pooled(parts)

    def test_one_modified_statistic(self):
        n,g,y = self.a
        for bad in [(0,g,y),(True,g,y),(n,g.astype(float),y),(n,g,y.astype(float)),
                    (n,g,y[:1]),(n,g[:1],y),(n,g,-y),(n,-g,y),(n,g+np.triu(g),y),
                    (n,g.astype(np.int64),y+100000),(n,g.reshape(1,3,3),y)]:
            with self.assertRaises(ValueError):
                align.pooled([self.a,bad])
        with self.assertRaises(ValueError):
            align.pooled([])

    def test_impossible_marginals(self):
        for gram,targets in [(np.eye(2,dtype=int),np.zeros((2,2),dtype=int)),
                             (np.array([[1,3],[3,1]]),np.eye(2,dtype=int))]:
            with self.assertRaises(ValueError):
                align.pooled([(2,gram,targets)])

    def test_merging_and_withdrawal(self):
        other = self.x[:,:1]*3
        b = align.statistics(other)
        np.testing.assert_array_equal(align.pooled([self.a,b]),ridge(np.concatenate([self.x,other],axis=1)))
        np.testing.assert_array_equal(align.pooled([b,self.a]),align.pooled([self.a,b]))
        np.testing.assert_array_equal(align.pooled([self.a]),ridge(self.x))

    def test_invalid_training_input(self):
        for invalid in [self.x*1025,-self.x,self.x.astype(float),self.x[0]]:
            with self.assertRaises(ValueError):
                align.statistics(invalid)


class Assignment(unittest.TestCase):
    def test_optimal_exhaustive(self):
        rng = np.random.default_rng(31241)
        for size in range(1,8):
            x = rng.integers(-4,5,(size,5))
            y = rng.integers(-4,5,(size,5))
            p = align.optimal(x,y)
            s = (x@y.T).tolist()
            def merit(q):
                return sum(s[i][k] for i,k in enumerate(q))
            self.assertEqual(sorted(p),list(range(size)))
            self.assertEqual(merit(p),max(map(merit,permutations(range(size)))))

    def test_avoid_greedy_trap(self):
        eye = np.eye(2,dtype=int)
        self.assertListEqual(align.optimal(eye,np.array([[10,9],[8,0]])).tolist(),[1,0])

    def test_invalid_bounds(self):
        eye = np.eye(2,dtype=int)
        for a,b in [(eye,eye[:1]),(eye.astype(float),eye),(eye[0],eye[1]),(eye[:0],eye[:0])]:
            with self.assertRaises(ValueError):
                align.optimal(a,b)
        with self.assertRaises(ArithmeticError):
            align.optimal(eye*2**42,eye*2**10)

    def test_unavailable_or_duplicated_slots(self):
        eye = np.eye(2,dtype=int)
        for rows in ([0,0],[1,2],[-2,1],[0.,1.],[1]):
            with self.assertRaises(ValueError):
                align.apply(eye,[eye],[np.array(rows)])
        np.testing.assert_array_equal(align.apply(eye,[eye],[np.array([-1,1])]),[[1,0],[0,2]])
        np.testing.assert_array_equal(align.apply(eye,[],[]),eye)

    def test_source_order_and_recovery(self):
        eye = np.eye(3,dtype=int)
        a,b = eye[[1,0,2]],eye[[2,0,1]]
        def fuse(*sources):
            return align.apply(eye,sources,[align.optimal(eye,v) for v in sources])
        np.testing.assert_array_equal(fuse(a,b),fuse(b,a))
        np.testing.assert_array_equal(fuse(a),2*eye)
        np.testing.assert_array_equal(fuse(),eye)
        for count in (0,38,77):
            ids = layout(27840,0,count)
            self.assertEqual(sum(k!=v for k,v in enumerate(ids)),count)
            self.assertEqual(sorted(ids),list(range(77)))
