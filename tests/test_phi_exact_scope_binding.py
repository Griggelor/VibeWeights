"""Model-free scope diagnostic tests, no model load."""
from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_exact_scope_binding as m

class ScopeContract(unittest.TestCase):
    def test_cohort(self):
        parts=m.preflight()
        self.assertEqual(len(parts['validation']),10)
        self.assertEqual(len(parts['held']),15)
        self.assertEqual(sum(r['task']=='fact' for r in parts['held']),12)
        for r in parts['held']:
            for arm in m.ARMS:
                for rec in m.record(r,arm):
                    self.assertTrue(all(v in m.prompt(r,arm,'sparse') and v in m.prompt(r,arm,'keyed') for v in rec))

    def test_same_type_wrong_scope_has_no_value_cue(self):
        for r in m.cohort('held'):
            if r['group']!='code':continue
            for w in 'ab':
                self.assertEqual(m.record(r,'match-'+w)[0][2],m.record(r,'wrong-field-'+w)[0][2])
                self.assertEqual(m.record(r,'match-'+w)[0][2],m.record(r,'wrong-entity-'+w)[0][2])
                self.assertEqual(m.expected(r,'wrong-field-'+w),'unknown')
                self.assertEqual(m.expected(r,'wrong-entity-'+w),'unknown')

    def test_absolute_rejection_gate(self):
        rows=[]
        for r in m.cohort('held'):
            forms={}
            for form in m.FORMATS:
                arms={}
                for arm in m.ARMS:
                    want=m.expected(r,arm)
                    scores=None if r['task']=='text' else {k:{'sum':-1. if k==want else -10.} for k in m.options(r)}
                    arms[arm]=dict(expected=want,output={'bounded':True,'terminated':True},
                        likelihoods=scores,preferred=None if scores is None else want)
                forms[form]=arms
            rows.append(dict(**r,formats=forms))
        s=m.summarize(rows,'keyed')
        self.assertTrue(m.qualified(s,'free') and m.qualified(s,'score'))
        for r in rows:
            if r['task']=='fact' and r['group']=='code':
                r['formats']['keyed']['wrong-field-a']['output']['bounded']=False
        self.assertFalse(m.qualified(m.summarize(rows,'keyed'),'free'))
        self.assertTrue(m.qualified(m.summarize(rows,'sparse'),'free'))

if __name__=='__main__':unittest.main()
