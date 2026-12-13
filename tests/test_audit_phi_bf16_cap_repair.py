import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_bf16_cap_repair as a
class RepairFixture(unittest.TestCase):
    def test_exact_safe_and_bad(self):
        h=np.ones((2,4),dtype=np.float32);d=np.array([[.01,-.01,0,0],[.5,-.5,.5,-.5]],dtype=np.float32)
        out,q,s,safe=a.repair(h,d)
        self.assertEqual(safe.tolist(),[True,False])
        np.testing.assert_array_equal(out[0],d[0]);np.testing.assert_array_equal(q[0],a.rounded(h,d)[0])
        self.assertTrue(a.feasible(h,q).all());self.assertEqual(s[0],1.);self.assertLess(s[1],1.)
    def test_zero_and_signed_zero(self):
        h=np.array([[0.,-0.,0.,0.]],dtype=np.float32);d=np.ones_like(h)
        out,q,s,safe=a.repair(h,d)
        self.assertFalse(safe[0]);self.assertTrue(a.feasible(h,q).all())
        np.testing.assert_array_equal(q.view(np.uint32),h.view(np.uint32))
    def test_bad_abi(self):
        h=np.ones((1,2),dtype=np.float32);d=np.full_like(h,np.nan)
        with self.assertRaises(RuntimeError):a.repair(h,d)
        with self.assertRaises(RuntimeError):a.repair(h+.001,h)
if __name__=='__main__':unittest.main()
