import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_native_conversation_comprehension as m
class TestComprehension(unittest.TestCase):
    def test_cohort(self):
        rows=m.rows();self.assertEqual(len(rows),36)
        self.assertEqual(len([r for r in rows if r['kind']=='explicit']),16)
        self.assertTrue(all(not r['context'] for r in rows if r['kind']=='base'))
    def test_guard(self):
        r=next(r for r in m.rows() if r['id']=='ferry-q0-a')
        self.assertTrue(m.grade(r,'The ferry leaves from the north quay.',True))
        for s in ('Not the north quay.','The south dock or the north quay.','The wooden pier and north quay.'):
            self.assertFalse(m.grade(r,s,True))
        self.assertFalse(m.grade(r,'The ferry leaves from the north quay.',False))
        u=next(r for r in m.rows() if r['kind']=='unknown')
        self.assertTrue(m.grade(u,"I don't know.",True))
        self.assertFalse(m.grade(u,"I don't know, maybe the north quay.",True))
    def test_gate(self):
        results=[dict(id=r['id'],text="I don't know." if r['wanted']=='unknown' else r['anchors'][0]+'.',
                      terminated=True,diagnostic_correct=True) for r in m.rows()]
        self.assertTrue(m.summarize(results)['lexical_gate'])
        results[1].update(text='unknown',diagnostic_correct=False)
        results[4].update(text='unknown',diagnostic_correct=False)
        self.assertFalse(m.summarize(results)['lexical_gate'])
if __name__=='__main__':unittest.main()
