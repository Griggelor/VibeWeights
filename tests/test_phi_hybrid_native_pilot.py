import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_hybrid_native_pilot as p

class HybridPilotTest(unittest.TestCase):
    def test_exact_single_tensor_sidecar(self):
        import torch
        a=p.old.abi.template(0.)
        b=p.old.abi.template(.375)
        d=p.hybrid(a,{p.OUTPUT:b[p.OUTPUT]})
        self.assertEqual(tuple(d),p.old.abi.ORDER)
        for k in a:
            self.assertTrue(torch.equal(d[k],b[k] if k==p.OUTPUT else a[k]))
            self.assertFalse(d[k].data_ptr()==a[k].data_ptr())
        with self.assertRaises((ValueError,RuntimeError)):p.hybrid(a,{})
    def test_fixed_scope(self):
        self.assertEqual(set(p.PINS),{'a','a-control'})
        self.assertEqual(len(set(p.PROMPTS)),8)

if __name__=='__main__':unittest.main()
