import unittest
from unittest.mock import patch
import study as t
from vibeweights import scope12 as s


class StudyTests(unittest.TestCase):
    def test_budget_and_teacher_isolation(self):
        parent = t.student()[1]
        for name in t.methods()[1:]:
            mode,_,fault = name.partition('/')
            seen = set()
            def ask(x):
                self.assertNotIn(x,seen)
                self.assertTrue(2<=min(x)<=5)
                self.assertLessEqual(max(x),t.LIMITS[len(seen)//6])
                seen.add(x)
                a,b = x
                return a*b+(2*b if 67<=a<=152 else 0)
            with patch.object(t.stream,'cases',side_effect=AssertionError('future access')):
                run = t.episode(parent,ask,mode,fault,log=True)
            self.assertEqual(len(seen),36)
            self.assertEqual(len(run['history']),24)
            self.assertEqual(run['bits'],10 if fault=='missing' else 12)

    def test_noisy_evidence_and_unobserved_axis(self):
        history = [((a,2+a%4),0 if a<60 else 3*(2+a%4)) for a in range(50,74)]
        for i in [3,9,20]:
            history[i] = history[i][0],-17+i
        m = s.fit(history,32,128)
        self.assertEqual(m,s.Patch(0,'rate',3,60,128))
        self.assertIsNone(s.fit([((a,b),0) for (a,b),_ in history],32,128))

    def test_original_bank_unmodified(self):
        parent = t.student()[1]
        before = t.e.encode(parent)
        run = t.episode(parent,lambda x:(x[0]-x[0]//54)*x[1],'active')
        self.assertEqual(t.e.encode(parent),before)
        last = run['course'][-1]['model']
        rows = [(53,97),(54,97),(108,97),(324,53),(4097,90)]
        self.assertEqual(t.detached(parent,[last],[rows]),
                         [[(a-a//54)*b if a<=4096 else a*b for a,b in rows]])


if __name__=='__main__':
    unittest.main()
