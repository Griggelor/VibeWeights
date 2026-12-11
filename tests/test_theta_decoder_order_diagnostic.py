import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_decoder_order_diagnostic as p
class DecoderOrderTest(unittest.TestCase):
    def test_exact_and_nonexact(self):
        a=p.abi.template(.375);b=p.abi.template(.375)
        self.assertTrue(p.compare(a,b)['exact'])
        b[p.abi.ORDER[0]][0]=0.
        r=p.compare(a,b)
        self.assertFalse(r['exact'])
        self.assertEqual(sum(r['unequal_values'].values()),1)
    def test_scope(self):
        self.assertEqual(set(p.NEGATIVE),set(p.ARMS))
        self.assertEqual(len(set(p.ORDER)),4)
if __name__=='__main__':unittest.main()
