import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_theta_multiwindow_abi as p

class MultiwindowTest(unittest.TestCase):
    def test_native_order_and_count(self):
        m=p.adapter()
        self.assertEqual(tuple(m.state_dict()),p.ORDER)
        self.assertEqual(sum(v.numel() for v in m.parameters()),p.TOTAL)
        self.assertEqual(p.ROWS,(2048,2048,1346))
        with self.assertRaises(ValueError):p.check_order(dict(sorted(m.state_dict().items())))

    def test_schema_refuses_missing_or_wrong_dtype(self):
        a=p.template(0.)
        self.assertEqual(tuple(p.canonical(dict(reversed(list(a.items()))))),p.ORDER)
        a['instruction']=a['instruction'].half()
        with self.assertRaises(ValueError):p.canonical(a)
        del a['mix.bias']
        with self.assertRaises(ValueError):p.canonical(a)

if __name__=='__main__':unittest.main()
