import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_causal_budget_allocation as a
class BudgetFixture(unittest.TestCase):
    def test_equal_budget_and_multiplicity(self):
        H=np.array([[1.,0.],[1.,0.],[0.,1.]],dtype=np.float32);h=np.ones((3,4),dtype=np.float32);g=np.zeros_like(h);g[0,0]=-1.;g[1,0]=-3.;g[2,0]=-1.
        d,r=a.allocate(h,H,g,np.ones(3,dtype=bool),[(1,),(1,),(2,)],.1)
        self.assertAlmostEqual(a.norm(d),.1);np.testing.assert_array_equal(d[0],d[1]);self.assertAlmostEqual(d[0,0]/d[2,0],2.);self.assertLess(r['continuous_linear_prediction'],0.)
    def test_mask_and_cap(self):
        H=np.eye(2,dtype=np.float32);h=np.ones((2,4),dtype=np.float32);g=-h
        d,r=a.allocate(h,H,g,np.array([True,False]),[(1,),(2,)],.1);self.assertFalse(np.any(d[1]));self.assertAlmostEqual(a.norm(d),.1)
        with self.assertRaises(RuntimeError):a.allocate(h,H,g,np.array([True,False]),[(1,),(2,)],1.)
    def test_reject_inconsistent_prefix(self):
        H=np.eye(2,dtype=np.float32);h=np.ones((2,4),dtype=np.float32)
        with self.assertRaises(RuntimeError):a.allocate(h,H,-h,np.ones(2,dtype=bool),[(1,),(1,)],.1)
if __name__=='__main__':unittest.main()
