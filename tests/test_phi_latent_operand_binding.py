import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_latent_operand_binding as p


class OperandTests(unittest.TestCase):
    def test_cohort(self):
        self.assertEqual(p.preflight(),160)
        self.assertEqual(len(p.corpus('validation')),4)
        self.assertEqual(len(p.corpus('held')),6)

    def test_offsets(self):
        self.assertEqual(p.indices(' x code',[(0,2),(2,7)],(3,7)),[1])
        with self.assertRaises(ValueError):
            p.indices('xcode',[(0,5)],(1,5))
        with self.assertRaises(ValueError):
            p.indices('code',[(0,1)],(0,4))
        with self.assertRaises(ValueError):
            p.span('code code','code')

    def test_calibration_and_counterfactual(self):
        rows=[]
        for fam in p.corpus('validation'):
            for q in fam['queries']:
                for r in fam['records']:
                    e=q['entity']==r['entity'];f=q['field']==r['field']
                    scores={m:{'entity':float(e),'field':float(f)} for m in ('literal','lexical')+p.NATIVE}
                    for m in p.BASELINES:
                        if q['alias']:
                            scores[m]['field']=0.
                    rows.append(dict(family=fam['family'],query=q['id'],alias=q['alias'],
                        entity_match=e,field_match=f,scores=scores))
        d=p.decide(rows)
        self.assertEqual(d['selected'],'middle')
        self.assertTrue(p.absolute(d['validation']['middle']))
        self.assertTrue(p.scientific_gate(rows,d['validation'],d))
        self.assertFalse(p.absolute(d['validation']['literal']))
        corrupted=rows[:-1]
        with self.assertRaises(ValueError):
            p.summarize(corrupted,'middle',d['thresholds']['middle'])


if __name__=='__main__':
    unittest.main()

