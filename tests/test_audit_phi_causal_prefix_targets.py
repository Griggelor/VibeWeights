import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_causal_prefix_targets as a
class PrefixGeometryFixture(unittest.TestCase):
    def test_exact_collision_floor(self):
        H=np.array([[1.,0.],[1.,0.],[0.,1.]],dtype=np.float32);G=np.array([[1.],[-1.],[2.]],dtype=np.float32);W=np.array([[0.,2.]],dtype=np.float32)
        r=a.geometry(H,G,W,[(1,),(1,),(2,)],.001)
        self.assertEqual(r['rank'],2);self.assertEqual(r['shared_rows'],2);self.assertAlmostEqual(r['relative_collision_floor'],1/np.sqrt(3));self.assertAlmostEqual(r['collision_squared_error_share'],1.);self.assertEqual(r['relative_reachable_error'],0.)
    def test_mismatched_partition(self):
        H=np.eye(2,dtype=np.float32);G=np.ones((2,1),dtype=np.float32);W=np.ones((1,2),dtype=np.float32)
        with self.assertRaises(RuntimeError):a.geometry(H,G,W,[(1,),(1,)],.001)
    def test_compatible_targets(self):
        H=np.array([[1.,0.],[1.,0.],[0.,1.]],dtype=np.float32);G=np.array([[1.],[1.],[2.]],dtype=np.float32);W=np.array([[1.,2.]],dtype=np.float32)
        r=a.geometry(H,G,W,[(1,),(1,),(2,)],.001)
        self.assertEqual(r['relative_collision_floor'],0.);self.assertEqual(r['relative_ridge_error'],0.)
if __name__=='__main__':unittest.main()
