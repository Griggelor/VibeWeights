"""Cross-stage mistakes that high end scores can hide."""
from copy import deepcopy
import unittest
import compact
import stream
import study as s
import specialize
from vibeweights import growth12 as g


class State(unittest.TestCase):
    def setUp(self):
        self.a,self.b = s.TEACH,s.CHECK
        self.empty = compact.pack(stream.begin(self.a,self.b),{})
        self.row = s.read('qwen')['deltas'][:24]

    def step(self,old,name='qwen',answer=lambda x:int(x[0])):
        return compact.extend(g.encode(old),g.digest(old),self.a,self.b,name,self.row,answer)

    def test_isolation(self):
        saved = deepcopy(self.empty)
        learned,_ = self.step(saved)
        self.assertEqual(self.empty,saved)
        initial = deepcopy(learned)
        for name in ('qwen',''):
            with self.assertRaises(ValueError):
                self.step(learned,name)
        with self.assertRaises(ValueError):
            self.step(learned,'phi',lambda _:True)
        self.assertEqual(initial,learned)

    def test_bad_evidence(self):
        learned,_ = self.step(self.empty)
        for corrupt in ([-1],[1.1],[0.2,0.3]):
            copy = deepcopy(learned)
            row = copy['support']['qwen']
            row[:1] = corrupt
            with self.assertRaises(ValueError):
                self.step(copy,'phi')

    def test_binding(self):
        state,_ = self.step(self.empty)
        for teach,remove in [(self.a[::-1],()),(self.a,['missing'])]:
            with self.assertRaises(ValueError):
                compact.restore(g.encode(state),g.digest(state),teach,self.b,remove)

    def test_constant_host(self):
        def replay(values):
            return list(stream.replay(self.a,self.b,[('a',values)],lambda x:int(x[-1])))
        self.assertEqual(replay(None),replay([7.5]*24))

    def test_no_conflict(self):
        result = specialize.continue_learning(self.a+self.b,{},lambda x:int(x[0]),'conflict',32)
        self.assertIsNone(result['forked_at'])
        self.assertTrue(all(g.infer(result['child'],x)==int(x[0]) for x in s.TEST))

    def test_reject_foreign_point(self):
        with self.assertRaises(ValueError):
            specialize.continue_learning(self.a+self.b,{s.TEST[0]:1},None,'conflict',1)


if __name__=='__main__':
    unittest.main()
