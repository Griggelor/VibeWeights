import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_native_qualitative_physics as m
class TestPhysics(unittest.TestCase):
    def test_fixed_cohort(self):
        rows=m.cohort()
        self.assertEqual(len(rows),22)
        self.assertEqual(sum(r['kind']=='transfer' for r in rows),12)
        for a,b in zip(rows[:12:2],rows[1:12:2],strict=True):
            self.assertEqual(a['question'],b['question'])
            self.assertNotEqual(a['context'],b['context'])
            self.assertNotIn(a['criterion'],str(a['context']))
        self.assertEqual(sum(r['kind']=='revision' for r in rows),4)
    def test_criteria_not_in_messages(self):
        for r in m.cohort():
            self.assertNotIn(r['criterion'],str(r['context'])+r['question'])
if __name__=='__main__':unittest.main()
