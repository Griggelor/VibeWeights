import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_portable_native_fidelity as p
class PortableNativeFidelityTest(unittest.TestCase):
    def test_scope(self):
        self.assertEqual(len(p.PROMPTS),8)
        self.assertFalse(set(p.PROMPTS)&set(p.full.PROMPTS))
        self.assertEqual(len(p.ARMS),6)
        self.assertEqual(p.ARM,'b-control')
if __name__=='__main__':unittest.main()
