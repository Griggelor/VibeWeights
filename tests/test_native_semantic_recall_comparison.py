import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_native_semantic_recall_comparison as m
class TestRecallCohort(unittest.TestCase):
    def test_cohort(self):
        c=m.cohort()
        self.assertEqual(len(c['items']),3)
        self.assertEqual(len(c['queries']),11)
        self.assertEqual(sum(q[2] is None for q in c['queries']),5)
        self.assertEqual(sum(x['anchor']=='Averwick' for x in c['items']),2)
if __name__=='__main__':unittest.main()
