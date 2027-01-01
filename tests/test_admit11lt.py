from unittest import TestCase

import numpy as np

from vibeweights.admit11lt import supported
from vibeweights import partial11ju as ju


class Admission(TestCase):
    def setUp(self):
        self.x = (np.eye(18,dtype='i8')*256).reshape(3,6,18)
        self.bank = np.repeat(np.eye(3,dtype='i8')*100,6,axis=1)
        self.ids = np.arange(3)

    def test_strict_wins_and_minimum_support(self):
        for n in range(1,7):
            bank = self.bank.copy()
            bank[0,n:6] = 0
            wanted = [0 if n>=3 else -1,1,2]
            self.assertEqual(supported(self.x,bank,self.ids).tolist(),wanted)

    def test_three_false_matches_cancel_three_true(self):
        self.bank[0,3:6] = 0
        self.bank[0,:3] = 500
        self.bank[0,6:9] = 101
        self.bank[1,9:12] = 300
        self.assertEqual(supported(self.x,self.bank,self.ids).tolist(),[-1,1,2])
        self.bank[0,8] = 100
        self.assertEqual(supported(self.x,self.bank,self.ids).tolist(),[0,1,2])

    def test_permutation_and_stale_assignment(self):
        bank = self.bank[::-1]
        with self.assertRaises(ValueError):
            supported(self.x,bank,self.ids)
        np.testing.assert_array_equal(supported(self.x,bank,self.ids[::-1]),self.ids[::-1])
        np.testing.assert_array_equal(supported(self.x[:,::-1],self.bank,self.ids),self.ids)

    def test_ambiguous_source_and_empty_bank(self):
        self.bank[1] = self.bank[0]
        self.assertEqual(supported(self.x,self.bank,np.array([-1,-1,2])).tolist(),[-1,-1,2])
        self.bank[1] = 0
        with self.assertRaises(ValueError):
            supported(self.x,self.bank,self.ids)

    def test_strict_subset_of_reciprocal_candidates(self):
        rng = np.random.default_rng(108)
        for c in (2,4,9):
            x = rng.integers(1,20,(c,6,23))
            bank = rng.integers(-3000,3000,(c,23))
            ids = ju.links(ju.unit(ju.ridge(x)),bank,0)['mutual']
            result = supported(x,bank,ids)
            self.assertTrue(((ids==result)|(result==-1)).all())
            self.assertFalse(np.shares_memory(ids,result))
