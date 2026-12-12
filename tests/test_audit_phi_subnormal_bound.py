import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_subnormal_bound as a
class SubnormalFixture(unittest.TestCase):
    def test_exact_bit_decode(self):
        x=np.array([1,0x80000001,0x007fffff,0x00800000,0x3f800000],dtype=np.uint32).view(np.float32)
        v,s=a.decode(x)
        np.testing.assert_array_equal(s,[True,True,True,False,False])
        np.testing.assert_array_equal(v,[2**-149,-2**-149,(2**23-1)*2**-149,2**-126,1.])
    def test_subnormal_operand_and_daz(self):
        f=np.array([[[1.,2.,3.]]],dtype=np.float32)
        w=np.array([[2**-140,0.,0.],[0.,0.,1.]],dtype=np.float32)
        h=np.full((1,1,2),1e4,dtype=np.float64)
        for q in (2**-140,0.):
            d=np.array([[[q,3.]]],dtype=np.float32)
            x=a.forward_bound(d,f,w,h)
            self.assertTrue(x['conditional_dot_bound_pass']);self.assertEqual(x['subnormal_weights'],1)
        d[0,0,1]=4.
        self.assertFalse(a.forward_bound(d,f,w,h)['conditional_dot_bound_pass'])
    def test_no_cap_waiver(self):
        f=np.ones((1,1,3),dtype=np.float32);w=np.ones((2,3),dtype=np.float32)
        d=np.full((1,1,2),3.,dtype=np.float32)
        self.assertFalse(a.forward_bound(d,f,w,np.ones((1,1,2),dtype=np.float64))['all_cap_inactive_by_bound'])
if __name__=='__main__':unittest.main()
