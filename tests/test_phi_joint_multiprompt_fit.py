import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import probe_phi_joint_multiprompt_fit as a
class MultipromptFixture(unittest.TestCase):
    def test_fixed_split(self):
        fit,transfer=a.split_rows();self.assertEqual(len(fit),4);self.assertEqual(len(transfer),12)
        self.assertEqual(sum(a.scope(r,fit)=='new-template' for r in transfer),4)
        self.assertEqual(sum(a.scope(r,fit)=='new-practice-identity' for r in transfer),8)
    def test_joint_fit(self):
        cases=[]
        for i in range(4):
            H=np.eye(4,dtype=np.float32)[i:i+1];h=np.ones((1,2),dtype=np.float32);q=h.copy();q[0,i%2]=2.
            cases.append(dict(H=H,h=h,y=h,d=np.zeros_like(h),q=q))
        w,update,ridge,goal=a.joint_fit(cases,np.zeros((2,4),dtype=np.float32))
        self.assertEqual(w.shape,(2,4));self.assertEqual(goal.shape,(4,2));self.assertEqual(ridge,.001)
        np.testing.assert_array_equal(w,update)
        with self.assertRaises(RuntimeError):a.joint_fit(cases[:3],np.zeros((2,4),dtype=np.float32))
    def test_observed_projection(self):
        import torch
        from vibeweights.causal_instruction import CausalInstructionAdapter
        adapter=CausalInstructionAdapter(4,width=2,max_fraction=.125)
        h=torch.ones((1,3,4),dtype=torch.bfloat16)
        base=dict(native=h,source=h.float(),fraction=.125)
        d,z,ok,H,p=a.observed_preflight(adapter,base)
        self.assertTrue(ok);self.assertEqual(tuple(H.shape),(1,3,2));self.assertEqual(tuple(p.shape),(1,3,4))
        self.assertTrue(torch.equal(z,h));self.assertTrue(torch.equal(d,p));self.assertFalse(bool(p.any()))
        with torch.no_grad():adapter.output.weight.fill_(.01)
        d,z,ok,H,p=a.observed_preflight(adapter,base)
        self.assertTrue(ok);self.assertTrue(torch.equal(p,adapter.output(H)))
        self.assertTrue(torch.equal(d,adapter(base['source'],h.float())))
    def test_scope_and_readout(self):
        p,enabled=a.check();self.assertEqual(enabled,a.gate(p))
        with self.assertRaises(RuntimeError):a.gate(dict(p,fit_ids=p['fit_ids'][:3]))
        with self.assertRaises(RuntimeError):a.gate(dict(p,qualified=True,original=None,independent_audit=None))
        self.assertTrue(a.classify([3,2],[3,2],[2],None));self.assertFalse(a.classify([3,2],[3,2],[2],'second-cap'))
if __name__=='__main__':unittest.main()
