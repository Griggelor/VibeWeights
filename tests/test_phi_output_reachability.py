import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_output_reachability as p
import torch

class ReachabilityFixture(unittest.TestCase):
    def test_fixed_ridge(self):
        h=torch.eye(3,dtype=torch.float32)
        g=torch.tensor([[1.,-2.],[0.,3.],[-1.,4.]])
        w,r=p.fit_output(h,g)
        self.assertAlmostEqual(r,.001)
        self.assertTrue(torch.allclose(h@w.T,g/1.001,atol=1e-6,rtol=1e-6))
        self.assertEqual(p.relative(g,g),0.)
    def test_rank_deficient_and_degenerate(self):
        h=torch.tensor([[1.,2.],[1.,2.]])
        w,r=p.fit_output(h,torch.ones((2,3)))
        self.assertTrue(torch.isfinite(w).all())
        with self.assertRaises(RuntimeError):p.fit_output(torch.zeros_like(h),torch.ones((2,3)))
    def test_disabled_gate(self):
        m=dict(contract=p.CONTRACT,direct_run=p.DIRECT_RUN,direct_head=p.DIRECT_HEAD,ridge_relative=.001,
            qualified=False,direct_final=None,independent_audit=None,retained_training_authorized=False,admission=False)
        self.assertFalse(p.gate(m));m['qualified']=True
        with self.assertRaises((RuntimeError,TypeError)):p.gate(m)
if __name__=='__main__':unittest.main()
