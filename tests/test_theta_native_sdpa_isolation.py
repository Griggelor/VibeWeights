import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_native_sdpa_isolation as p
class NativeSDPAIsolationTest(unittest.TestCase):
    def test_metric(self):
        import torch
        x=torch.tensor([1.,2.],dtype=torch.bfloat16)
        self.assertTrue(p.metric(x,x)['exact'])
        y=torch.tensor([1.,3.],dtype=torch.bfloat16)
        r=p.metric(x,y)
        self.assertEqual(r['unequal'],1)
        self.assertEqual(r['max_abs'],1.)
        self.assertFalse(r['exact'])
if __name__=='__main__':unittest.main()
