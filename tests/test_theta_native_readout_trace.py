import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_native_readout_trace as p
class TraceTest(unittest.TestCase):
    def test_native_mirror_exact(self):
        import torch
        from vibeweights.causal_instruction import CausalInstructionAdapter
        torch.manual_seed(402)
        m=CausalInstructionAdapter(12,width=4,max_fraction=.125)
        with torch.no_grad():
            m.output.weight.normal_()
            for n in (1,8,32):
                x=torch.randn(2,n,12);y=torch.randn(2,n,12)
                t=p.trace(m,x,y)
                self.assertEqual(tuple(t),p.ORDER)
                self.assertTrue(torch.equal(t['delta'],m(x,y)))
    def test_first_difference_order(self):
        a={k:'same' for k in p.ORDER};b=dict(a)
        self.assertIsNone(p.first_difference(a,b))
        b['delta']='different';b['q']='different'
        self.assertEqual(p.first_difference(a,b),'q')
