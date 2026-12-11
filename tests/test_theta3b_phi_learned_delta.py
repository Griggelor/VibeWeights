import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta3b_phi_learned_delta as p

class LearnedDeltaTest(unittest.TestCase):
    def test_exact_initializer_hash(self):
        from unittest.mock import patch
        from pathlib import Path
        report={'material':{'a':{'training':{'before':p.INIT_HASH}}}}
        actual=p.model_hash(p.abi.adapter())
        with patch.object(p.discovery,'read',return_value=report):
            if actual==p.INIT_HASH:
                self.assertEqual(p.ref.state_digest(p.initial(Path('.'))),p.ref.state_digest(p.abi.adapter().state_dict()))
            else:
                # Historical seed is not a portable weight artifact. Never accept a different hash.
                with self.assertRaises((ValueError,RuntimeError)):p.initial(Path('.'))
            with patch.object(p,'model_hash',return_value='0'*64):
                with self.assertRaises((ValueError,RuntimeError)):p.initial(Path('.'))
    def test_difference_and_add(self):
        import torch
        a=p.abi.template(.375);b=p.abi.template(0.)
        d=p.difference(a,b)
        self.assertTrue(all(torch.equal(d[k],a[k]) for k in a))
        self.assertTrue(p.roundtrip_receipt(a,b,d)['exact'])
        self.assertTrue(all(torch.equal(a[k],p.add_delta(b,d)[k]) for k in a))
        # Deliberately adversarial float32 cancellation is explicitly recorded.
        a[p.abi.ORDER[0]][0]=1e-10
        b[p.abi.ORDER[0]][0]=1.
        d=p.difference(a,b)
        receipt=p.roundtrip_receipt(a,b,d)
        self.assertFalse(receipt['exact'])
        self.assertEqual(receipt['unequal_values'][p.abi.ORDER[0]],1)
if __name__=='__main__':unittest.main()
