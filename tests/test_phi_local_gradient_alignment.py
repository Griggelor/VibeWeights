import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_local_gradient_alignment as m
class TestAlignment(unittest.TestCase):
    def test_pullback_finite_difference(self):
        H=np.array([[1.,2.],[3.,4.],[1e4,1e4]])
        g=np.array([[4.,5.],[6.,7.],[1e4,1e4]])
        mask=np.array([True,True,False])
        W=np.array([[.2,.3],[.4,.5]])
        G=m.pullback(H,g,mask)
        f=lambda s:float(np.sum((H[mask]@(s*W).T)*g[mask]))
        self.assertAlmostEqual(float(np.sum(G*W)),(f(1e-5)-f(-1e-5))/2e-5)
    def test_same_coordinates_and_zero(self):
        a=np.array([[1.,0.],[0.,0.]])
        self.assertEqual(m.cosine(a,a),1.)
        self.assertEqual(m.cosine(a,-a),-1.)
        self.assertIsNone(m.cosine(a,np.zeros_like(a)))
        with self.assertRaises(RuntimeError):m.cosine(a,a.ravel())
    def test_reference_excluded(self):
        a=np.array([[1.,0.],[0.,0.]])
        b=np.array([[0.,1.],[0.,0.]])
        labels=[0,1,0,1]
        grads=[[a,-a],[-b,b],[b,-b],[-b,b]]
        r=m.measure(grads,labels)
        self.assertEqual(r['rows'][0]['leave_one_identity_out'],0.)
        self.assertEqual(len(r['rows'][0]['individual']),3)
if __name__=='__main__':unittest.main()
