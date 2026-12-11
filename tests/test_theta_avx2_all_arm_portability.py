import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_avx2_all_arm_portability as p
class AllArmPortabilityTest(unittest.TestCase):
    def test_fixed_remaining_arms(self):
        self.assertEqual(set(p.ARMS),set(p.bundle.EXPECTED)-{'b-control'})
        self.assertEqual(set(p.MANIFESTS),set(p.ARMS))
        self.assertEqual(len(set(p.MANIFESTS.values())),3)
        self.assertTrue(all(len(v)==64 for v in p.MANIFESTS.values()))
if __name__=='__main__':unittest.main()
