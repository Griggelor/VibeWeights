import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_conversational_fact_offspring as m
class TestConversation(unittest.TestCase):
    def test_cohort(self):
        c=m.cohort()
        self.assertEqual(len(c['facts']),4)
        self.assertEqual(sum(len(x['held']) for x in c['facts']),8)
        self.assertNotEqual(c['conversations']['a'],c['conversations']['b'])
        for f in c['facts']:
            self.assertIn(f['old'],m.conversation(f,'a')[0]['content'])
            self.assertIn(f['a'],m.conversation(f,'a')[-1]['content'])
            self.assertNotIn(f['b'],m.conversation(f,'a')[-1]['content'])
    def test_lexical_guard(self):
        f=m.FACTS[0]
        self.assertEqual(m.grade('Above the eastern stairwell.',f),'a')
        self.assertEqual(m.grade('Inside the western boathouse.',f),'b')
        for s in ('Not above the eastern stairwell.', 'Eastern stairwell or western boathouse.', 'I do not know.', 'Maybe above the eastern stairwell.'):
            self.assertEqual(m.grade(s,f),'unresolved')
    def test_clone(self):
        import torch
        x=torch.nn.Linear(3,2)
        y=m.clone(x)
        before=x.weight.detach().clone()
        with torch.no_grad():y.weight.add_(1)
        self.assertTrue(torch.equal(x.weight,before))
        self.assertFalse(torch.equal(y.weight,x.weight))
if __name__=='__main__':unittest.main()
