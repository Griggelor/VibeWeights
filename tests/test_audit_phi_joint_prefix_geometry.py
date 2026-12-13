import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_joint_prefix_geometry as a
class GeometryFixture(unittest.TestCase):
    def test_exact_duplicate_control(self):
        H=np.eye(2,dtype=np.float32);W=np.zeros((3,2),dtype=np.float32)
        G=np.array([[.1,.2,.3],[.2,.3,.1]],dtype=np.float32)
        w,r=a.fit(H,W,G);d,dr=a.fit(np.concatenate([H,H]),W,np.concatenate([G,G]))
        self.assertEqual(r,dr);self.assertLess(a.norm(d.T-G),a.norm(w.T-G))
    def test_prediction_and_cap(self):
        H=np.ones((1,2),dtype=np.float32);W=np.zeros((3,2),dtype=np.float32)
        h=np.ones((1,3),dtype=np.float32)
        self.assertTrue(a.eq(a.predict(H,W,h),h))
        W.fill(.01);z=a.predict(H,W,h);self.assertTrue(a.cap(h,z))
        self.assertGreater(a.norm(z-h),0)
    def test_shape_rank(self):
        H=np.eye(2,dtype=np.float32);q=a.shape_stats(np.concatenate([H,H]))
        self.assertEqual(q['rank'],2);self.assertEqual(q['rows'],4)
if __name__=='__main__':unittest.main()
