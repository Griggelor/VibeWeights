import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_fp32_forward_bound as a

class BoundFixture(unittest.TestCase):
    def test_cancellation_and_exact_control(self):
        f=np.array([[[1e8,1.,-1e8]]],dtype=np.float32)
        w=np.array([[1.,1.,1.],[1.,0.,0.]],dtype=np.float32)
        h=np.full((1,1,2),1e10,dtype=np.float64)
        actual=np.array([[[0.,1e8]]],dtype=np.float32)
        r=a.forward_bound(actual,f,w,h)
        self.assertTrue(r['conditional_dot_bound_pass'])
        self.assertFalse(r['original_approximate_check_pass'])
        actual[0,0,0]=1e5
        self.assertFalse(a.forward_bound(actual,f,w,h)['conditional_dot_bound_pass'])
    def test_cap_is_not_waived(self):
        f=np.ones((1,1,3),dtype=np.float32);w=np.ones((2,3),dtype=np.float32)
        h=np.ones((1,1,2),dtype=np.float64);actual=np.full((1,1,2),3.,dtype=np.float32)
        self.assertFalse(a.forward_bound(actual,f,w,h)['all_cap_inactive_by_bound'])
    def test_disabled_gate(self):
        p=dict(contract=a.CONTRACT,run=a.original.RUN,head=a.original.HEAD,enabled=False,index=None,
            original_audit_attempt=None,model_reexecution=False,historical_gate_waived=False,admission=False)
        self.assertFalse(a.gate(p));p['enabled']=True
        with self.assertRaises(RuntimeError):a.gate(p)
if __name__=='__main__':unittest.main()
