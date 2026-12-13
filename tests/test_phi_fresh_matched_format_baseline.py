import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_fresh_matched_format_baseline as m

class TestMatchedFormat(unittest.TestCase):
    def setUp(self):
        self.c=m.cohort()
    def test_matched_designs(self):
        a,b=[{r['id'] for r in self.c['practice'] if r['template'] in fs} for fs in m.DESIGNS.values()]
        self.assertEqual((len(a),len(b),len(a&b)),(16,16,8))
        self.assertFalse(set(m.FIT)&set(m.TRANSFER))
        self.assertEqual(len(self.c['transfer']),24)
        self.assertEqual(m.sha(m.canonical(self.c)),m.sha(m.canonical(m.cohort())))
    def records(self):
        rows=[]
        for r in self.c['practice']:
            def gen(w):
                return dict(tokens=m.TARGETS[r['labels'][w]],terminated=True)
            rows.append(dict(id=r['id'],arms={'zero':gen('a'),'explicit-a':gen('a'),'explicit-b':gen('b')}))
        return rows
    def test_absolute_paired_gate(self):
        rows=self.records()
        self.assertTrue(m.summarize(rows,self.c['practice'],[200020])['positive_control_pass'])
        rows[0]['arms']['explicit-b']=rows[0]['arms']['explicit-a']
        self.assertTrue(m.summarize(rows,self.c['practice'],[200020])['positive_control_pass'])
        rows[1]['arms']['explicit-b']=rows[1]['arms']['explicit-a']
        self.assertFalse(m.summarize(rows,self.c['practice'],[200020])['positive_control_pass'])
    def test_fail_closed_missing_duplicate_and_bad_eos(self):
        rows=self.records()
        for bad in (rows[:-1], [rows[0]]+rows[:-1]):
            with self.assertRaises(RuntimeError): m.summarize(bad,self.c['practice'],[200020])
        rows[0]['arms']['zero']={'tokens':[200020,1291],'terminated':False}
        with self.assertRaises(RuntimeError): m.summarize(rows,self.c['practice'],[200020])
    def test_no_forced_output_credit(self):
        self.assertFalse(m.exact([1291],[1291,200020],[200020]))
        self.assertFalse(m.exact([1291,18789],[1291,200020],[200020]))
        self.assertTrue(m.exact([1291,200020],[1291,200020],[200020]))
if __name__=='__main__': unittest.main()
