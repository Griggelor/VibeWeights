import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_same_host_sequence as a
class AuditFixture(unittest.TestCase):
    def test_rounding(self):
        h=np.array([1.,-1.,0.],dtype=np.float32);d=np.array([.001,-.125,0.],dtype=np.float32)
        np.testing.assert_array_equal(a.cast(h,d),[1.,-1.125,0.])
    def test_prefix(self):
        arrays={f'case.base.{k}':np.ones((1,2,2),dtype=np.float32) for k in ('native','actual','source')}
        arrays.update({f'case.prefix_base.{k}':np.ones((1,1,2),dtype=np.float32) for k in ('native','actual','source')})
        self.assertTrue(a.prefix_equal(arrays,'case',1,'case.prefix_base'))
        arrays['case.prefix_base.source'][0,0,0]=2.
        self.assertFalse(a.prefix_equal(arrays,'case',1,'case.prefix_base'))
        self.assertEqual(a.direct_check(arrays,'case','row',np.ones((1,2,2)),[1,2],[2],1,dict(tokens=[],terminated=False,exact_target=False,blocked_reason='prefix-boundary-mismatch')),[])
    def test_wrong_first_stop(self):
        x=np.zeros((1,200064),dtype=np.float32);x[0,4]=2.
        arrays={'row.greedy.first.logits':x}
        self.assertEqual(a.fitted_check(arrays,'case','row',[1,2],[2],dict(tokens=[4],terminated=False,exact_target=False,blocked_reason='wrong-first-token'),True,True),[4])
        with self.assertRaises(RuntimeError):a.fitted_check(arrays,'case','row',[1,2],[2],dict(tokens=[4],terminated=False,exact_target=False,blocked_reason=None),True,True)
if __name__=='__main__':unittest.main()
