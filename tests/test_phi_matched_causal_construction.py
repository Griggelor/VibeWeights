import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import phi_matched_causal_construction as m

class TestCausalConstruction(unittest.TestCase):
    def setUp(self):
        self.H=np.array([[1,0],[1,0],[0,1],[1,1]],np.float32)
        self.h=np.full((4,4),8,np.float32)
        self.g=np.array([[2,0,0,0],[-1,0,0,0],[0,1,0,0],[1,1,1,1]],np.float32)
        self.mask=np.array([True,True,True,False])
        self.keys=((1,),(1,),(2,),(3,))
    def test_compressed_ridge_matches_expanded(self):
        w,r=m.construct(self.H,self.h,self.g,self.mask,self.keys)
        # Exact class-mean direction and half-cap target: h norm 16, radius 1.
        goal=np.array([[-1,0,0,0],[-1,0,0,0],[0,-1,0,0],[0,0,0,0]],np.float64)
        X=self.H.astype(np.float64);ridge=.001*np.mean(np.sum(X*X,axis=1))
        expected=np.linalg.solve(X.T@X+ridge*np.eye(2),X.T@goal).T.astype(np.float32)
        np.testing.assert_allclose(w,expected,rtol=1e-6,atol=1e-8)
        self.assertEqual((r['classes'],r['rows'],r['excluded']),(3,4,1))
    def test_contradictory_shared_prefix_fails(self):
        h=self.h.copy();h[1,0]=9
        with self.assertRaises(RuntimeError):m.construct(self.H,h,self.g,self.mask,self.keys)
        mask=self.mask.copy();mask[1]=False
        with self.assertRaises(RuntimeError):m.construct(self.H,self.h,self.g,mask,self.keys)
        H=self.H.copy();H[1,1]=1
        with self.assertRaises(RuntimeError):m.construct(H,self.h,self.g,self.mask,self.keys)
    def test_cancelling_gradients_fail_closed(self):
        g=np.zeros_like(self.g);g[0,0]=1;g[1,0]=-1
        with self.assertRaises(RuntimeError):m.construct(self.H,self.h,g,self.mask,self.keys)
    def test_complete_geometry_only_equal_budget(self):
        H=np.eye(2,dtype=np.float32);h=np.full((2,4),8,np.float32)
        w=np.array([[.5,0],[0,.5],[0,0],[0,0]],np.float32)
        weights={k:w*(1+(i%2)) for i,k in enumerate(m.KEYS)}
        matched,r=m.equalize(H,h,weights)
        self.assertEqual(set(matched),set(m.KEYS))
        self.assertAlmostEqual(r['budget'],np.sqrt(.5))
        self.assertTrue(all(v['norm']==r['budget'] for v in r['receipts'].values()))
        self.assertTrue(all(m.realized(H,h,W)[1]==r['budget'] for W in matched.values()))
        del weights[m.KEYS[0]]
        with self.assertRaises(RuntimeError):m.equalize(H,h,weights)
    def test_zero_candidate_cannot_be_hidden(self):
        H=np.eye(2,dtype=np.float32);h=np.full((2,4),8,np.float32)
        weights={k:np.ones((4,2),np.float32)*.5 for k in m.KEYS}
        weights[m.KEYS[0]]=np.zeros((4,2),np.float32)
        with self.assertRaises(RuntimeError):m.equalize(H,h,weights)
if __name__=='__main__':unittest.main()
