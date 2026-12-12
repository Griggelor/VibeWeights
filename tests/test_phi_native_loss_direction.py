import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_native_loss_direction as p
class DirectionTest(unittest.TestCase):
    def test_exact_pins_and_fixed_grid(self):
        p.check()
        rows=[dict(factor=f,positive={'loss':4.+f}) for f in p.FACTORS]
        r=p.direction_summary(rows)
        self.assertEqual(r['positive_descent_factors'],[])
        self.assertEqual(r['negative_descent_factors'],[-2.,-1.,-.25])
        self.assertEqual(r['unchanged_factors'],[0.])
        self.assertEqual(r['original_factor_delta'],1.)
        with self.assertRaises(RuntimeError):p.direction_summary(rows[:-1])
