import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_granite_cpu_layer_localization as p


class LocalizationTest(unittest.TestCase):
    def test_exact_and_first_divergence(self):
        a=np.array([0.,1.,2.],dtype=np.float32)
        b=np.array([-0.,1.,2.],dtype=np.float32)
        c=np.array([0.,1.,3.],dtype=np.float32)
        self.assertTrue(p.measure(a,a)['exact'])
        self.assertEqual(p.measure(a,b)['differing'],1)
        self.assertEqual(p.measure(a,b)['max_abs'],0.)
        m={'embedding':p.measure(a,a),'layer-00':p.measure(a,c),'first-logits':p.measure(a,a)}
        self.assertEqual(p.first_difference(list(m),m),'layer-00')
        self.assertAlmostEqual(m['layer-00']['relative_l2'],1/np.sqrt(5))
        with self.assertRaises(RuntimeError):
            p.first_difference(['embedding'],m)
        with self.assertRaises(RuntimeError):
            p.measure(a,np.array([1.],dtype=np.float32))
        with self.assertRaises(RuntimeError):
            p.measure(a,np.array([0.,1.,np.nan],dtype=np.float32))
