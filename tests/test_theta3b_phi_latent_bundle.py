import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta3b_phi_latent_bundle as p
class LatentBundleTest(unittest.TestCase):
    def test_exact_pins_exclude_source_weights(self):
        for a in p.EXPECTED:
            self.assertEqual(set(p.pins(a)),set(p.FILES))
            self.assertFalse(any('reconstructed' in n for n in p.FILES))
            self.assertEqual(len(set(p.EXPECTED[a])),3)
    def test_schema_only_readout(self):
        import torch
        torch.set_num_threads(2)
        a=p.readout(p.abi.template(0.))
        self.assertEqual(len(a),6)
        self.assertTrue(all(x['delta_norm']==0. for x in a))
        self.assertEqual(a,p.readout(p.abi.template(0.)))
if __name__=='__main__':unittest.main()
