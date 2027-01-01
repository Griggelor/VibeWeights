from itertools import product
import json
import unittest
from vibeweights import carry12 as c


class CarryTests(unittest.TestCase):
    def test_lossless(self):
        for weights in ([0.,0.,0.],[0.12,0.12,-1.09],[-2.8,1.15,3.8],
                        [1.,1.,-9.],[0.001,0.0002,-0.002]):
            reduced = json.loads(json.dumps(c.compact(weights)))
            for x,y,z in product(range(10),range(10),range(2)):
                gold = int(weights[0]*x + weights[1]*(y+z) + weights[2]>0)
                self.assertEqual(c.predict(reduced,x,y,z),gold)

    def test_malformed(self):
        for w in ([1,True,0], [1,1], [1,1,1<<4096], [1,1,float('nan')], [0,0,float('inf')]):
            self.assertFalse(c.valid(w))
        for args in ((1,1,2), (1,-1,0), (True,0,1), (10,1,0)):
            with self.assertRaises(ValueError):
                c.predict([1,1,-9],*args)

    def test_no_rounding_through_zero(self):
        self.assertEqual(c.predict([1,1,-9],4,5,0),0)
        self.assertEqual(c.predict([1,1,-9],4,5,1),1)
