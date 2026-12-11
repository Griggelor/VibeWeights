import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_cross_vendor_readout as p
class VendorTest(unittest.TestCase):
    def test_gate(self):
        self.assertFalse(p.qualified(True,['Intel Xeon A','Intel Xeon B']))
        self.assertFalse(p.qualified(False,['Intel Xeon','AMD EPYC']))
        self.assertTrue(p.qualified(True,['Intel Xeon','AMD EPYC']))
        self.assertFalse(p.qualified(True,['Intel Xeon','other']))
    def test_immutable_reference(self):
        p.core()
