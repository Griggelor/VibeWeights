import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_representable_residual as p
import torch

class DirectResidualFixture(unittest.TestCase):
    def test_scope_and_stable_ties(self):
        g=torch.tensor([[[1.,-3.,3.,1.],[100.,100.,100.,100.]]],dtype=torch.bfloat16)
        ix,s=p.coordinates(g,1,3)
        self.assertEqual(ix.tolist(),[1,2,0])
        self.assertEqual(s.tolist(),[1,-1,-1])
        self.assertTrue(torch.equal(p.signs_for(s,'ascent'),-s))
    def test_exact_coordinate_change_and_cap(self):
        h=torch.ones((1,2,4),dtype=torch.bfloat16);y=h.clone()
        ix=torch.tensor([0,2]);s=torch.tensor([1,-1],dtype=torch.int8)
        q,r=p.perturb(h,y,ix,s,1,.125)
        self.assertTrue(r['cap_pass']);self.assertEqual(r['changed'],2)
        self.assertEqual(q.reshape(-1)[0].item(),1.0078125)
        self.assertEqual(q.reshape(-1)[2].item(),.99609375)
        self.assertTrue(torch.equal(h,y))
        _,blocked=p.perturb(h,y,ix,s,16,.0001)
        self.assertFalse(blocked['cap_pass'])
    def test_fail_closed_duplicate_and_nonzero_budget(self):
        h=torch.ones((1,1,4),dtype=torch.bfloat16)
        with self.assertRaises(RuntimeError):p.perturb(h,h,torch.tensor([0,0]),torch.tensor([1,-1],dtype=torch.int8),1,.125)
        with self.assertRaises(RuntimeError):p.coordinates(torch.zeros_like(h),1,1)

if __name__=='__main__':unittest.main()
