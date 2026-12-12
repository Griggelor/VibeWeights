import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_fitted_output_suffix as p
import torch

class SuffixFixture(unittest.TestCase):
    def test_margin(self):
        r={'positive':{'fitted':{'loss_delta':-.5}},'negative':{'fitted':{'loss_delta':-.2}}}
        self.assertAlmostEqual(p.margin(r,'fitted'),.3)
        r['negative']['fitted']=None;self.assertIsNone(p.margin(r,'fitted'))
    def test_cap(self):
        h=torch.ones((1,2,4),dtype=torch.bfloat16)
        self.assertTrue(p.cap(h,h,.125))
        self.assertFalse(p.cap(h,2*h,.125))
        with self.assertRaises(RuntimeError):p.cap(h,h.float(),.125)
    def test_disabled_gate(self):
        m=dict(contract=p.CONTRACT,run=p.RUN,head=p.HEAD,qualified=False,original_final=None,
            independent_bound_audit=None,fit_authorized=False,retained_training_authorized=False,admission=False)
        self.assertFalse(p.gate(m));m['qualified']=True
        with self.assertRaises((RuntimeError,TypeError)):p.gate(m)
if __name__=='__main__':unittest.main()
