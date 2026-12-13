import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_causal_material_svd as a
class IndependentSVDFixture(unittest.TestCase):
    def test_svd_matches_dual(self):
        H=np.array([[1.,0.],[1.,0.],[0.,2.]],dtype=np.float32);G=np.array([[1.,0.],[-1.,0.],[2.,1.]],dtype=np.float32);r=.001
        x=H.astype(np.float64);y=G.astype(np.float64);ref=(x.T@np.linalg.solve(x@x.T+r*np.eye(len(x)),y)).T.astype(np.float32)
        np.testing.assert_allclose(a.svd_fit(H,G,r),ref,atol=1e-7,rtol=1e-7)
    def test_compatible_mask(self):
        H=np.array([[1.,0.],[1.,0.],[0.,1.]],dtype=np.float32);h=np.ones((3,4),dtype=np.float32);g=np.array([[1.,0.,0.,0.],[-2.,0.,0.,0.],[1.,1.,1.,1.]],dtype=np.float32);req=np.array([[-.1,0.,0.,0.],[.1,0.,0.,0.],[0.,0.,0.,0.]],dtype=np.float32);mask=np.array([True,True,False])
        v,n=a.compatible(h,H,g,req,mask,[(1,),(1,),(2,)],'aggregate-raw')
        self.assertEqual(n,2);self.assertGreater(v[0,0],0.);np.testing.assert_array_equal(v[0],v[1]);self.assertFalse(np.any(v[2]))
        with self.assertRaises(RuntimeError):a.compatible(h,H,g,req,mask,[(1,),(3,),(2,)],'aggregate-raw')
    def test_negative_ridge(self):
        with self.assertRaises(RuntimeError):a.svd_fit(np.eye(2),np.eye(2),0.)
if __name__=='__main__':unittest.main()
