import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import probe_phi_dense_fit_functional as a
import torch
from test_phi_saved_fit_functional import SuffixFixture
class DenseFixture(unittest.TestCase):
    def test_exact_ridge(self):
        H=np.eye(2,dtype=np.float32);w=np.zeros((3,2),dtype=np.float32);h=np.ones((2,3),dtype=np.float32);d=np.zeros_like(h);q=h.copy();q[0,0]=2.
        z,u,r,g=a.fit(H,w,h,h,d,q)
        self.assertAlmostEqual(r,.001);np.testing.assert_allclose(z[0,0],1/1.001,rtol=1e-6);self.assertEqual(z[0,1],0.)
    def test_actual_fit_preflight(self):
        m,adapter,t=SuffixFixture().make_native_fixture();ids=(1,2,3);target=(4,12)
        b,H=a.observe_features(t,adapter,ids,target)
        d,q,ok=a.preflight(adapter,b);self.assertTrue(ok)
        z=a.measure_fit(t,adapter,ids,target,b,d,q);self.assertEqual(z['loss'],b['loss'])
        self.assertEqual(H.shape,(1,4,4))
    def test_gate(self):self.assertTrue(a.check()[1])
if __name__=='__main__':unittest.main()
