import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_function_guided_output_fit as p
class FunctionFitTest(unittest.TestCase):
    def test_matched_ridge_fixture(self):
        import torch
        g=torch.Generator().manual_seed(7)
        h=torch.randn(128,8,generator=g);w=torch.randn(4,8,generator=g);y=h@w.T
        initial=torch.zeros_like(w)
        a,r=p.fit_output(h,y,initial);b,s=p.fit_output(h,y,initial,True)
        self.assertLess(float((h@a.T-y).square().mean()),.0001)
        self.assertLess(float((h@a.T-y).square().mean()),float((h@b.T-y).square().mean()))
        self.assertEqual(r['rows'],s['rows'])
        self.assertEqual(r['ridge'],s['ridge'])
    def test_disjoint_cohorts(self):
        self.assertEqual(len(p.CALIBRATION_SEEDS),8)
        self.assertFalse(set(p.CALIBRATION_SEEDS)&set(p.HELD_SEEDS))
if __name__=='__main__':unittest.main()
