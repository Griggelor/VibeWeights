import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_actual_reference_readout as p
class ActualReferenceTest(unittest.TestCase):
    def test_scoped_hook(self):
        import torch
        from vibeweights.causal_instruction import CausalInstructionAdapter
        torch.manual_seed(405);m=CausalInstructionAdapter(12,width=4,max_fraction=.125).eval().requires_grad_(False)
        with torch.no_grad():
            m.output.weight.normal_()
            x=torch.randn(1,5,12);y=torch.randn(1,5,12)
            native=m(x,y);records=[]
            h=m.register_forward_hook(lambda a,b,c:p.reference_hook(a,b,c,records))
            try:result=m(x,y)
            finally:h.remove()
            self.assertTrue(torch.equal(records[0]['native_delta'],native))
            self.assertTrue(torch.equal(records[0]['reference_delta'],result))
            self.assertTrue(torch.equal(m(x,y),native))
    def test_zero_effect(self):
        import torch
        m=p.error(torch.zeros(2),torch.zeros(2));self.assertTrue(m['exact']);self.assertIsNone(m['relative_l2'])
