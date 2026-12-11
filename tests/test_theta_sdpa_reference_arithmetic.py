import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_sdpa_reference_arithmetic as p
class ReferenceArithmeticTest(unittest.TestCase):
    def test_tiny_actual_arithmetic(self):
        import torch
        g=torch.Generator().manual_seed(399)
        q,k,v=[torch.randn(1,2,7,4,generator=g).bfloat16() for _ in range(3)]
        x,r=p.reference(q,k,v,3)
        y=torch.nn.functional.scaled_dot_product_attention(q.double(),k.double(),v.double())
        self.assertTrue(torch.allclose(x,y,atol=1e-12,rtol=1e-12))
        self.assertEqual(len(r),6)
        self.assertEqual(p.reference(q,k,v,3)[1],r)
if __name__=='__main__':unittest.main()
