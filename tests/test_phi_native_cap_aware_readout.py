import sys,unittest
from pathlib import Path
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import probe_phi_native_cap_aware_readout as a
class NativeRepairFixture(unittest.TestCase):
    def test_strict_and_unchanged(self):
        h=torch.ones((1,2,4),dtype=torch.bfloat16);d=torch.tensor([[[.01,-.01,0,0],[.5,-.5,.5,-.5]]])
        out,q,s,safe=a.repair(h,d);self.assertEqual(safe.tolist(),[[True,False]])
        self.assertTrue(bool(a.feasible(h,q).all()));self.assertTrue(torch.equal(out[0,0],d[0,0]));self.assertEqual(float(s[0,0]),1.)
    def test_real_forward_hook(self):
        from vibeweights.causal_instruction import CausalInstructionAdapter
        adapter=CausalInstructionAdapter(4,width=2,max_fraction=.125);h=torch.ones((1,3,4),dtype=torch.bfloat16)
        with torch.no_grad():adapter.output.weight.fill_(.01)
        calls=[];handle=adapter.register_forward_hook(a.repair_hook(calls))
        try:
            d=adapter(h.float(),h.float());self.assertEqual(len(calls),1);self.assertTrue(torch.equal(d,calls[0][1]));self.assertTrue(bool(a.feasible(h,a.rounded(h,d)).all()))
        finally:handle.remove()
    def test_gate(self):
        p,enabled=a.check();self.assertEqual(enabled,a.check_plan(p))
        with self.assertRaises(RuntimeError):a.check_plan(dict(p,qualified=True,original=None,audit=None,geometry=None))
if __name__=='__main__':unittest.main()
