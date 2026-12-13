import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_feature_portability as a

class PortabilityAudit(unittest.TestCase):
    def test_feature_mismatch_is_not_exact(self):
        x=np.ones((2,2),dtype=np.float32);y=x.copy();y[0,0]=np.nextafter(np.float32(1),np.float32(2))
        z=a.compare(x,y);self.assertFalse(z['exact']);self.assertEqual(z['changed'],1);self.assertGreater(z['relative_l2'],0)
        self.assertTrue(a.compare(x,x)['exact'])
    def test_nonfinite_and_shape(self):
        with self.assertRaises(RuntimeError):a.compare(np.ones(2),np.ones(3))
        with self.assertRaises(RuntimeError):a.compare(np.array([np.nan]),np.ones(1))
    def test_fixed_ridge(self):
        H=np.eye(2,dtype=np.float32);w=np.zeros((3,2),dtype=np.float32);h=np.ones((2,3),dtype=np.float32);q=h.copy();q[0,0]=2.
        W,goal=a.solve(H,w,h,h,np.zeros_like(h),q)
        self.assertAlmostEqual(float(W[0,0]),1/1.001,places=6);self.assertEqual(goal[0,0],1);self.assertEqual(W[0,1],0)
if __name__=='__main__':unittest.main()
