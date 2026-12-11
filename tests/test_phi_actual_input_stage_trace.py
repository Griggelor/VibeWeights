import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_actual_input_stage_trace as p
class TraceTest(unittest.TestCase):
    def test_exact_core(self):p.check_core()
    def test_same_process_trace(self):
        import torch
        from vibeweights.causal_instruction import CausalInstructionAdapter
        torch.manual_seed(410);m=CausalInstructionAdapter(12,width=4,max_fraction=.125)
        with torch.no_grad():
            m.output.weight.normal_();x=torch.randn(1,7,12);y=torch.randn(1,7,12)
            a=p.fixed.reference(m,x,y);b=p.fixed.reference(m,x,y)
            self.assertEqual(tuple(a),p.old.ORDER)
            self.assertTrue(all(torch.equal(v,b[k]) for k,v in a.items()))
            self.assertLessEqual(p.core.error(m(x,y),a['delta'])['relative_l2'],p.fixed.LIMIT)
