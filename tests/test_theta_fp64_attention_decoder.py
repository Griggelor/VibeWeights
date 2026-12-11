import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_fp64_attention_decoder as p
class DecoderAttentionFixture(unittest.TestCase):
    def test_exact_reference_reuse(self):
        import torch
        g=torch.Generator().manual_seed(400)
        q,k,v=[torch.randn(1,2,9,4,generator=g).bfloat16() for _ in range(3)]
        y,h=p.attention(q,k,v)
        self.assertTrue(torch.equal(y,p.ref.reference(q,k,v)[0].bfloat16()))
        self.assertEqual(p.attention(q,k,v)[1],h)
        self.assertEqual(len(h),64)
if __name__=='__main__':unittest.main()
