import sys,unittest,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_step17_gradient_trace as p
class GradientTraceTest(unittest.TestCase):
    def test_exact_source(self):p.check()
    def test_detached_replay(self):
        import torch
        x={'x':torch.tensor([1.,2.,3.])};g={'x':torch.tensor([.1,.2,.3])}
        v=p.updated(x,g,.1,.5)
        self.assertTrue(torch.equal(v['x'],x['x'].clone().add_(g['x'],alpha=-.05)))
        self.assertTrue(torch.equal(x['x'],torch.tensor([1.,2.,3.])))
        self.assertAlmostEqual(p.accurate_norm(g.values()),p.native_norm(g.values()),places=14)
    def test_bound(self):
        self.assertLess(p.sum_error_bound(794752,2.62),2.423e-8)
