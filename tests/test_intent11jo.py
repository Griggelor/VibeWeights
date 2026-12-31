from hashlib import sha256
import unittest

import numpy as np

from vibeweights import portable11jo as portable
from vibeweights import intent11jo as weights
import intent11jo as study


class Input(unittest.TestCase):
    def test_hashing_order_and_counts(self):
        def row(text):
            return study.encode(study.tokens(text))
        np.testing.assert_array_equal(row('A car? 12'),row('12, CAR a'))
        self.assertFalse(np.array_equal(row('a car'),row('a car car')))
        with self.assertRaises(ValueError):
            row('?!')

    def test_reserved_positions_not_replaced(self):
        x = np.arange(10)[:,None]
        data = {'train':{'area':(x,)},'val':{'area':(x+10,)},
                'test':{'area':(np.arange(18,28)[:,None],)}}
        train,exam,gold = study.distinct(data)
        self.assertEqual(len(train[0]),10)
        self.assertEqual(exam.tolist(),[[k] for k in range(20,26)])
        self.assertEqual(gold.tolist(),[0]*6)

    def test_wrong_version(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as d:
            (Path(d)/'data_full.json').write_bytes(b'{}')
            with self.assertRaises(ValueError):
                study.source(d,'data_full.json')


class Weights(unittest.TestCase):
    def test_all_permutations(self):
        from itertools import permutations
        u = np.eye(4,dtype=np.int64)*30000
        for perm in permutations(range(4)):
            v = u[list(perm)]
            m = weights.lookup(u,v)
            for k in ('best','greedy','mutual'):
                np.testing.assert_array_equal(v[m[k]],u)
            np.testing.assert_array_equal(weights.fuse(u,[v],[m['mutual']]),weights.unit(u))

    def test_collision_and_ties(self):
        u = np.eye(3,dtype=np.int64)
        v = u[[1,1,1]]
        choices = weights.lookup(u,v)
        self.assertEqual(choices['strict'].tolist(),[-1]*3)
        self.assertEqual(choices['mutual'].tolist(),[0,1,2])
        self.assertEqual(sorted(choices['greedy'].tolist()),[0,1,2])

    def test_do_not_assign_consumed_slot_twice(self):
        u = np.eye(3,dtype=np.int64)
        v = np.array([[0,0,9],[0,2,0],[0,2,0]])
        p = weights.lookup(u,v)['mutual']
        self.assertEqual(p.tolist(),[-1,1,0])
        self.assertEqual(weights.fuse(u,[v],[p])[0].tolist(),[32768,0,0])

    def test_unavailable_offer(self):
        u = np.eye(3,dtype=np.int64)
        for indices in ([0,1,3],[-2,1,0],[0,0],[0.,1.,2.]):
            with self.assertRaises(ValueError):
                weights.fuse(u,[u],[np.array(indices)])
        np.testing.assert_array_equal(weights.fuse(u,[],[]),u)

    def test_ridge_dual_and_primal(self):
        rng = np.random.default_rng(42)
        for width in (2,25):
            x = rng.integers(0,100,size=(4,4,width))
            rows = x.reshape(-1,width)
            expected = np.linalg.solve(rows.T@rows+np.sum(x*x)/16*np.eye(width),x.sum(axis=1).T)
            np.testing.assert_array_equal(weights.ridge(x),np.rint(expected.T*10**9))
        with self.assertRaises(ValueError):
            weights.ridge(np.zeros((2,2,2),dtype=int))

    def test_layout(self):
        for n in (0,7,15):
            p = study.layout(27800,0,n)
            self.assertEqual(sorted(p),list(range(150)))
            self.assertEqual(sum(i!=k for i,k in enumerate(p)),10*n)
            self.assertTrue(all(i//15==k//15 for i,k in enumerate(p)))


class Packet(unittest.TestCase):
    def test_corruption(self):
        packet = portable.pack(np.array([[1,-1],[0,2]]))
        check = sha256(packet).hexdigest()
        self.assertEqual(portable.unpack(packet,check).tolist(),[[1,-1],[0,2]])
        with self.assertRaises(ValueError):
            portable.unpack(packet[:-1],check)
        for v in [b'',packet+b'a',b'XXXX'+packet[4:]]:
            with self.assertRaises(ValueError):
                portable.unpack(v,sha256(v).hexdigest())

    def test_reject_unsafe_weights(self):
        for row in [2**31,-2**31-1]:
            with self.assertRaises(ValueError):
                portable.pack(np.array([[row]]))
        with self.assertRaises(ArithmeticError):
            portable.predict(np.array([[2**40]]),np.array([[2**13]]))

    def test_isolated_deployment(self):
        weights = np.array([[4,-1],[7,2],[-1,-1]])
        x = np.array([[0,0],[1,1]])
        y,ties = portable.predict(x,weights)
        self.assertEqual(ties,1)
        self.assertEqual(y.tolist(),[0,1])
        study.isolated([weights],x)
