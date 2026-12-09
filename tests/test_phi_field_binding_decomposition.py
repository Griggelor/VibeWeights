"""Model-free dev340 contract tests."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_field_binding_decomposition as m

class DecompositionTests(unittest.TestCase):
    def test_cohort(self):
        p=m.preflight()
        self.assertEqual((len(p['validation']),len(p['held'])),(10,15))
        self.assertTrue(set(x['request'] for x in p['validation']).isdisjoint(x['request'] for x in p['held']))
    def test_distinct_modes(self):
        row=next(r for r in m.cohort('held') if r['group']=='code')
        for arm in ('wrong-field-a','wrong-field-b'):
            self.assertEqual(m.expected(row,arm,'value'),'unknown')
            self.assertEqual(m.expected(row,arm,'scope_check'),'unknown')
            self.assertEqual(m.expected(row,arm,'field_read'),row['wrong_field'])
        self.assertEqual(m.expected(row,'wrong-entity-a','field_read'),row['field'])
        self.assertEqual(m.expected(row,'wrong-entity-a','scope_check'),'unknown')
        self.assertNotEqual(m.expected(row,'match-a','value'),m.expected(row,'match-b','value'))
        self.assertEqual(m.expected(row,'match-a','field_read'),m.expected(row,'match-b','field_read'))
    def test_gates_not_interchangeable(self):
        def fake(r,mode,wrong=False):
            arms={}
            for a in m.ARMS:
                w=m.expected(r,a,mode)
                good=not(wrong and a.startswith('wrong-field'))
                arms[a]={'output':{'bounded':good,'terminated':True},'preferred':w if good else 'not-right','expected':w}
            return arms
        rows=[]
        for r in m.cohort('held'):
            modes={mode:fake(r,mode,wrong=mode=='value') for mode in (m.MODES if r['task']=='fact' else ('value',))}
            rows.append(dict(**r,modes=modes))
        summary={mode:m.summarize(rows,mode) for mode in m.MODES}
        gates=m.gates(summary)
        self.assertFalse(gates['value']['free']);self.assertFalse(gates['value']['score'])
        self.assertTrue(gates['field_read']['free']);self.assertTrue(gates['scope_check']['score'])
    def test_full_answer(self):
        self.assertTrue(m.bounded('The answer is rack code.','rack code'))
        self.assertFalse(m.bounded('rack code or drawer code','rack code'))
        self.assertFalse(m.bounded('not unknown','unknown'))
if __name__=='__main__':unittest.main()
