import json
import unittest
try:
    import numpy as np
except ImportError:
    np = None
else:
    from vibeweights.stop11ac import initial, plan

@unittest.skipIf(np is None, "optional NumPy")

class StopTest(unittest.TestCase):
    def setUp(self):
        self.p = np.array([[.01+i*.01, .99-i*.01] for i in range(16)])
        self.y = np.ones(16, int)

    def test_conflict_requeries_and_fixed_cost(self):
        a = plan(0, self.p, self.y, initial(), corruption=0)
        self.assertGreaterEqual(len(a['journal']), 3)
        self.assertEqual(a['choice'], 1)
        for mode, count in [('fixed4',4), ('fixed12',12), ('random4',4), ('random12',12)]:
            self.assertEqual(len(plan(0,self.p,self.y,initial(),policy=mode)['journal']), count)

    def test_abstain_when_indistinguishable(self):
        p = np.full((16,2), .5)
        a = plan(0,p,self.y,initial())
        self.assertIsNone(a['choice'])
        self.assertEqual(len(a['journal']),12)

    def test_checkpoint_and_withdrawal_propagate(self):
        state = initial()
        a = plan(0,self.p,self.y,state,corruption=0)
        resumed = plan(0,self.p,self.y,state,corruption=0,checkpoint=json.loads(json.dumps(a['journal'][:1])))
        self.assertEqual(a,resumed)
        omitted = a['journal'][0][0]
        clean = plan(0,self.p,self.y,state,corruption=0,omit=omitted)
        self.assertNotIn(omitted, [i for i,_ in clean['journal']])
        later = plan(0,self.p,self.y,clean['state'])
        replay = plan(0,self.p.copy(),self.y.copy(),json.loads(json.dumps(clean['state'])))
        self.assertEqual(later,replay)
        self.assertNotEqual(clean['state'], state)

if __name__ == '__main__':
    unittest.main()
