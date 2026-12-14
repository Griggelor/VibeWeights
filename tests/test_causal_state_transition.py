import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_causal_state_transition as m
class TestTransition(unittest.TestCase):
    def test_matched_cohort(self):
        rows=m.cohort();self.assertEqual(len(rows),16)
        for a,b in zip(rows[::2],rows[1::2],strict=True):
            self.assertEqual(a['arm'],'direct');self.assertEqual(b['arm'],'scaffold')
            self.assertEqual(m.messages(a)[1:],m.messages(b)[1:])
            self.assertNotEqual(m.messages(a)[0],m.messages(b)[0])
            self.assertNotIn(a['criterion'],str(m.messages(a)))
            self.assertNotIn(b['criterion'],str(m.messages(b)))
        for a,b in zip(rows[:12:4],rows[2:12:4],strict=True):
            self.assertEqual(a['question'],b['question'])
            self.assertNotEqual(a['law'],b['law'])
            self.assertNotEqual(a['criterion'],b['criterion'])
if __name__=='__main__':unittest.main()
