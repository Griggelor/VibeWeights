"""Integration boundaries, separate reference answers and private inference checks."""
from pathlib import Path
import unittest
from unittest.mock import patch
import panel
import reach
import trial as t
from vibeweights import intent12 as l, explore12 as e

ROOT = Path(__file__).resolve().parent


class Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.student = l.load((ROOT/'vetted.json').read_bytes().strip())
        cls.bank = t.start()
        cls.data = t.read()

    def test_examples_are_not_exams(self):
        changed = t.episode(self.bank,self.data,boundary=True)
        self.assertEqual(len(changed['contacts']),132)
        self.assertEqual(len({(key,n) for key,host,n in changed['contacts']}),132)
        self.assertEqual(changed['usable'],88)
        self.assertEqual(changed,t.episode(self.bank,self.data,boundary=True,reverse=False))
        self.assertEqual(changed['result']['bank'][:13],self.bank)
        self.assertEqual(l.export(changed['result']),(ROOT/'vetted.json').read_bytes().strip())
        with patch.object(panel,'exam',side_effect=AssertionError('exam used')):
            raw = t.episode(self.bank,self.data)
        self.assertEqual(raw['contacts'],changed['contacts'])

    def test_dialogue_all_arguments(self):
        correct = wrong = abstain = 0
        for i in t.TASKS:
            xs = panel.exam(i)
            for x in xs:
                seen = set()
                def answer(pair,y):
                    self.assertNotIn(pair,seen)
                    self.assertNotEqual(pair,x)
                    seen.add(pair)
                    return y==panel.answer(i,pair)
                k,trace = reach.dialogue(self.student,x,answer,limit=5,extra=1,target=True)
                self.assertEqual(len(seen),len(trace))
                self.assertLessEqual(len(seen),6)
                if k is None:
                    abstain += 1
                elif all(e.infer(self.student[0][k],p)==panel.answer(i,p) for p in xs):
                    correct += 1
                else:
                    wrong += 1
        self.assertEqual((correct,wrong,abstain),(480,0,180))

    def test_no_answer_on_failed_last_check(self):
        for fault in (False,None):
            def response(pair,y):
                a,b = map(int,pair)
                if a>9:
                    return fault
                return a*b==int(y)
            k,trace = reach.dialogue(self.student,('300','4'),response,limit=5,target=True)
            self.assertIsNone(k)
            self.assertEqual(len(trace),6)
            self.assertGreater(int(trace[-1][0][0]),300)
            with self.assertRaises(ValueError):
                reach.dialogue(self.student,('300','4'),response,extra=-1)

    def test_same_outputs_over_a_small_range_are_not_proof(self):
        def threshold(pair,y):
            a,b = map(int,pair)
            return (a-a//100)*b==int(y)
        k,_ = reach.dialogue(self.student,('7','4'),threshold,limit=5,target=True)
        self.assertIsNotNone(k)
        self.assertFalse(threshold(('200','3'),e.infer(self.student[0][k],('200','3'))))
        k,_ = reach.dialogue(self.student,('200','3'),threshold,limit=5,target=True)
        self.assertIsNone(k)


if __name__=='__main__':
    unittest.main()
