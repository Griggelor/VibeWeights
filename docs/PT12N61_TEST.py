"""Meter independent calls, recompute forecasts and vary source order."""
import unittest
import PT12N61_QUESTIONS as q


class Planning(unittest.TestCase):
    def setUp(self):
        self.keys = [format(i*5%64,'06b') for i in range(32)]
        self.rows = [[int(x[j]) for x in self.keys[:24]] for j in range(4)]

    def check(self,rows,mode='dispute'):
        ledger = {}
        def judge(x):
            self.assertIn(x,self.keys)
            self.assertNotIn(x,ledger)
            ledger[x] = int(x[2]!=x[3] and x[1]=='1')
            return ledger[x]
        head,trace,loss = q.run(self.keys[:24],self.keys[24:],rows,q.s.ZERO,judge,mode,12)
        self.assertEqual(len(ledger),12)
        self.assertEqual(list(ledger),[x for x,*_ in trace])
        expected = [0]*6
        for i,(x,options,j,pred) in enumerate(trace):
            self.assertEqual(self.keys[j],x)
            self.assertIn(j,options)
            if i>=4:
                for k,v in enumerate(pred):
                    self.assertIn(v,(0,1))
                    expected[k] += int(v!=ledger[x])
        self.assertEqual(loss,expected)
        return head,list(ledger)

    def test_permutation_and_metering(self):
        self.assertEqual(self.check(self.rows),self.check(self.rows[::-1]))

    def test_common_prefix(self):
        paths = [self.check(self.rows,m)[1] for m in ('pooled','leader','equal','dispute')]
        self.assertTrue(all(path[:4]==paths[0][:4] for path in paths))

    def test_invalid_budget(self):
        with self.assertRaises(ValueError):
            q.run(self.keys[:24],self.keys[24:],self.rows,q.s.ZERO,None,'pooled',33)


if __name__=='__main__':
    unittest.main()
