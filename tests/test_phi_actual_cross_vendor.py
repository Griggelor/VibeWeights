import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_actual_cross_vendor as p
class VendorGateTest(unittest.TestCase):
    def test_exact_core(self):p.check_core()
    def test_vendor_and_parity(self):
        c=dict(exact={k:True for k in p.KEYS})
        rows={'r1':{'cases':[c]}}
        self.assertTrue(p.qualified(rows,['Intel Xeon','AMD EPYC']))
        self.assertFalse(p.qualified(rows,['Intel Xeon','Intel Xeon2']))
        c['exact']['native_delta']=False
        self.assertTrue(p.qualified(rows,['Intel Xeon','AMD EPYC']))
        c['exact']['logits.reference']=False
        self.assertFalse(p.qualified(rows,['Intel Xeon','AMD EPYC']))
