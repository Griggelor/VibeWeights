import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_fixed_order_readout as p
class ReferenceTest(unittest.TestCase):
    def test_dot_odd_and_bias(self):
        import torch
        a=torch.tensor([[1.,2.,3.],[-1.,2.,5.]])
        b=torch.tensor([[3.,2.,1.],[2.,-3.,4.]])
        bias=torch.tensor([1.,2.])
        self.assertTrue(torch.equal(p.dots(a,b,bias),a@b.T+bias))
        self.assertTrue(torch.equal(p.pair_sum(a),torch.tensor([6.,6.])))
    def test_reference_fidelity(self):
        import torch
        from vibeweights.causal_instruction import CausalInstructionAdapter
        torch.manual_seed(403)
        m=CausalInstructionAdapter(12,width=4,max_fraction=.125)
        with torch.no_grad():
            m.output.weight.normal_()
            for n in (1,3,8):
                x=torch.randn(2,n,12);y=torch.randn(2,n,12)
                z=p.reference(m,x,y)
                self.assertLessEqual(p.metric(m(x,y),z['delta'])['relative_l2'],p.LIMIT)
                self.assertTrue(all(torch.equal(v,p.reference(m,x,y)[k]) for k,v in z.items()))
