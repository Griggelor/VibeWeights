import sys,unittest,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_causal_joint_native as a
class NativeCausalAuditFixture(unittest.TestCase):
    def test_exact_repair_and_corruption(self):
        h=np.ones((1,2,4),dtype=np.float32);d=np.array([[[.01,-.01,0,0],[.5,-.5,.5,-.5]]],dtype=np.float32)
        out,q,sc,sf=a.geometry.repair(h,d);r=a.repair_check(h,d,out,q,sc,sf.astype(np.int8))
        self.assertEqual(r['changed'],1)
        with self.assertRaises(RuntimeError):a.repair_check(h,d,out,q,np.ones_like(sc),sf.astype(np.int8))
    def test_plan_fail_closed(self):
        p=json.loads(a.PLAN.read_bytes());a.check_source();self.assertEqual(a.check_plan(p),p['scope']!='disabled')
        with self.assertRaises(RuntimeError):a.check_plan(dict(p,scope='final',shards=None))
    def test_exact_eos(self):
        g=dict(tokens=[1291,200020],terminated=True,blocked_reason=None)
        self.assertTrue(a.exact(g,[1291,200020]));self.assertFalse(a.exact(dict(g,terminated=False),[1291,200020]))
if __name__=='__main__':unittest.main()
