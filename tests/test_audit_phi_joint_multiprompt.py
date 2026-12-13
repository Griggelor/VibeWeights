import sys,unittest,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_joint_multiprompt as a
class AuditFixture(unittest.TestCase):
    def test_scope_and_controls(self):
        self.assertEqual(len(a.ROWS),16);self.assertEqual(len(a.FIT),4)
        self.assertEqual([sum(a.scope(k)==s for k in a.ROWS) for s in ('fit','new-template','new-practice-identity')],[4,4,8])
        for arm in a.ARMS:
            self.assertEqual(sum(a.word(k,arm)=='red' for k in a.FIT),2)
        self.assertEqual(sum(a.word(k,'a')!=a.word(k,'a-control') for k in a.FIT),2)
    def test_projection_and_corruption(self):
        H=np.ones((1,1,64),dtype=np.float32);w=np.full((3072,64),.001,dtype=np.float32)
        h=np.ones((1,1,3072),dtype=np.float32);p=H@w.T;d=p.copy();z=a.prior.bf(h+d)
        rec=a.projection_check(H,w,p,h,d,z);self.assertTrue(rec['physical_cap']);self.assertTrue(rec['scale_exact'])
        with self.assertRaises(RuntimeError):a.projection_check(H,w,p+.1,h,d,z)
        with self.assertRaises(RuntimeError):a.projection_check(H,w,p,h,d,z+.01)
    def test_state_hash(self):
        x={k:np.zeros(s,dtype=np.float32) for k,s in a.SHAPES.items()}
        h=a.state_hash(x);x['output.weight'][0,0]=1.
        self.assertNotEqual(h,a.state_hash(x))
        del x['query.weight']
        with self.assertRaises(RuntimeError):a.state_hash(x)
    def test_plan_fail_closed(self):
        p=json.loads(a.PLAN.read_bytes());a.check_source();self.assertEqual(a.check_plan(p),p['scope']!='disabled')
        with self.assertRaises(RuntimeError):a.check_plan(dict(p,scope='final',pre=None,final=None))
if __name__=='__main__':unittest.main()
