import unittest
from vibeweights.domain11ji import History, order


class Acquisition(unittest.TestCase):
    def test_feasible_binary_counts(self):
        for counters in [(3,3,1,1,1),(3,3,0,1,0),(3,3,2,3,3),(3,3,2,1,-1),
                         (False,3,1,2,3),(0,1,0,0,0),(1,2,3,3,0)]:
            with self.assertRaises(ValueError):
                History(*counters)

    def test_all_binary_tables(self):
        for n in range(5):
            for a in range(n+1):
                for b in range(n+1):
                    for conflict in range(n+1):
                        possible = any(a+b-2*j==conflict and a+b-j<=n for j in range(min(a,b)+1))
                        try:
                            History(5,n,a,b,conflict)
                        except ValueError:
                            self.assertFalse(possible)
                        else:
                            self.assertTrue(possible)

    def test_denominator_tracks_purchases(self):
        prior = (History(2,2,1,0,1),History(3,2,1,0,1))
        self.assertEqual(order(prior,5),(0,0,1,0,1))
        self.assertEqual(order(prior,5,'cycle',1),(1,0,1,0,1))
        self.assertEqual(order(prior,0),())

    def test_uncertainty_can_override_scarcity(self):
        values = (History(5,18,0,0,0),History(9,18,6,0,6))
        self.assertEqual(order(values,1),(1,))
        self.assertEqual(order(values,1,'least'),(0,))
        self.assertEqual(order(values,1,'error'),(1,))

    def test_invalid_purchases(self):
        h = (History(5,1,0,0,0),)
        for args in [((),1),(h,False),(h,-1),(h,1,'future'),(h,1,'cycle',1),((0,),1)]:
            with self.assertRaises(ValueError):
                order(*args)
