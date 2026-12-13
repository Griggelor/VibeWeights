import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_causal_joint_gradient as a
class JointGradientFixture(unittest.TestCase):
    def test_conflict_and_prompt_mask(self):
        H=np.array([[1.,0.],[1.,0.],[0.,1.]],dtype=np.float32);h=np.ones((3,4),dtype=np.float32)
        g=np.array([[1.,0.,0.,0.],[-2.,0.,0.,0.],[1.,1.,1.,1.]],dtype=np.float32);req=np.array([[-.1,0.,0.,0.],[.1,0.,0.,0.],[0.,0.,0.,0.]],dtype=np.float32)
        out,groups=a.compatible_targets(H,h,g,req,np.array([True,True,False]),[(1,),(1,),(2,)])
        self.assertEqual(groups,[[0,1],[2]]);self.assertGreater(out['aggregate-raw'][0,0],0.)
        np.testing.assert_array_equal(out['aggregate-raw'][0],out['aggregate-raw'][1]);self.assertFalse(np.any(out['aggregate-raw'][2]));self.assertFalse(np.any(out['renorm-mean-request']))
    def test_reject_incompatible_native(self):
        H=np.ones((2,2),dtype=np.float32);h=np.ones((2,4),dtype=np.float32);h[1,0]=2.
        with self.assertRaises(RuntimeError):a.compatible_targets(H,h,h,h,np.array([True,True]),[(1,),(1,)])
    def test_fit_and_measure(self):
        H=np.eye(2,dtype=np.float32);h=np.ones((2,4),dtype=np.float32);G=np.full((2,4),.05,dtype=np.float32);W=a.fit(H,G,.001)
        r,_=a.measure(H,W,h,-h,G,np.array([True,False]),[1,1]);self.assertTrue(r['physical_cap']);self.assertLess(r['linear_prediction_total'],0)
if __name__=='__main__':unittest.main()
