import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_local_rule_acquisition as p


class RuleTests(unittest.TestCase):
    def test_cohort(self):
        parts=p.preflight()
        self.assertEqual({k:len(v) for k,v in parts.items()},
                         {'practice':24,'validation':20,'held':28})
        self.assertEqual(sum(r['labels']!=r['controls'] for r in parts['practice']),12)
        for r in parts['held']:
            if r['kind']=='rule':
                self.assertNotIn(r['labels']['a'],r['prompt'])
                self.assertNotIn(r['labels']['b'],r['prompt'])
                self.assertIn(r['labels']['a'],p.explicit(r,'a'))

    def test_gate_and_controls(self):
        def out(word):return dict(text=word,terminated=True)
        b=[];h=[]
        for r in p.cohort('validation'):
            x=out(r['labels']['a'] if r['kind']=='text' else 'unknown')
            arms={'base':x,'zero':x}
            b.append(dict(**r,arms={**arms,**({'explicit-'+w:out(r['labels'][w]) for w in ('a','b')} if r['kind']=='rule' else {})}))
            h.append(dict(**r,arms={**arms,'a':out(r['labels']['a']),'b':out(r['labels']['b']),
                'a-control':x,'b-control':x}))
        self.assertTrue(p.baseline_gate(p.baseline_summary(b)))
        self.assertTrue(p.learned_gate(p.summary(h)))
        for r in h:
            r['arms']['a-control']=r['arms']['a'];r['arms']['b-control']=r['arms']['b']
        self.assertFalse(p.learned_gate(p.summary(h)))
        for r in b:
            if r['kind']=='rule':r['arms']['explicit-a']=out('unknown')
        self.assertFalse(p.baseline_gate(p.baseline_summary(b)))
        self.assertFalse(p.correct(dict(text='not cedar',terminated=True),'cedar'))
        self.assertFalse(p.correct(dict(text='cedar',terminated=False),'cedar'))


if __name__=='__main__':
    unittest.main()

