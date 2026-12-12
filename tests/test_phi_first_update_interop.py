import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_first_update_interop as p

class InteropTest(unittest.TestCase):
    def test_exact_source_and_measure(self):
        p.check_sources()
        a=np.array([0.,1.,2.],dtype=np.float32)
        b=np.array([-0.,1.,3.],dtype=np.float32)
        self.assertEqual(p.measure(a,a)['differing'],0)
        self.assertEqual(p.measure(a,b),dict(elements=3,differing=2,max_abs=1.))
        with self.assertRaises(RuntimeError):p.measure(a,b.astype('f8'))
        with self.assertRaises(RuntimeError):p.measure(a,np.array([0.,1.,np.nan],dtype='f4'))
