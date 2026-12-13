import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import probe_phi_sequence_dense_fit as a
import probe_phi_dense_fit_functional as dense
from test_phi_saved_fit_functional import SuffixFixture

class SequenceDenseFixture(unittest.TestCase):
    def test_helpers_unchanged(self):
        for name in ('fit','observe_features','preflight','measure_fit','displacement_metrics'):
            self.assertIs(getattr(a,name),getattr(dense,name))
    def test_fixed_grid(self):
        self.assertEqual(len(a.seq.OBJECTIVES)*len(a.seq.ARMS)*len(a.seq.FRACTIONS),27)
    def test_gate_scope(self):
        p,enabled=a.check()
        self.assertEqual(enabled,a.gate(p))
        with self.assertRaises(RuntimeError):a.gate(dict(p,retained_training_authorized=True))
        with self.assertRaises(RuntimeError):a.gate(dict(p,qualified=True,independent_audit=None))
        with self.assertRaises(RuntimeError):a.gate(dict(p,original=dict(p['original'],id=1)))
    def test_ridge_and_actual_fixture(self):
        H=np.eye(2,dtype=np.float32);w=np.zeros((3,2),dtype=np.float32);h=np.ones((2,3),dtype=np.float32);q=h.copy();q[0,0]=2.
        z,_,r,_=a.fit(H,w,h,h,np.zeros_like(h),q)
        self.assertAlmostEqual(r,.001);np.testing.assert_allclose(z[0,0],1/1.001,rtol=1e-6)
        _,adapter,t=SuffixFixture().make_native_fixture();ids=(1,2,3);target=(4,12)
        base,features=a.observe_features(t,adapter,ids,target)
        d,q,ok=a.preflight(adapter,base);self.assertTrue(ok)
        self.assertEqual(a.measure_fit(t,adapter,ids,target,base,d,q)['loss'],base['loss'])
        self.assertEqual(features.shape,(1,4,4))
if __name__=='__main__':unittest.main()
