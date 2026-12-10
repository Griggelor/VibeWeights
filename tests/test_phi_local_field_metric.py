import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_local_field_metric as p

class FieldMetricTests(unittest.TestCase):
    def test_cohort(self):
        self.assertEqual(p.preflight(),288)

    def test_pair_gate_and_shuffle(self):
        pairs=[]
        for family in p.corpus('validation'):
            for q in family['queries']:
                for r in family['records']:
                    e=q['entity']==r['entity'];f=q['field']==r['field']
                    scores={m:float(f) for m in p.MODES}
                    if q['alias']:
                        for m in p.BASELINES:scores[m]=0.
                    pairs.append((0,1,dict(family=family['family'],query=q['id'],alias=q['alias'],
                        entity_match=e,field_match=f,entity_score=float(e),scores=scores)))
        rows=[x[2] for x in pairs]
        th={m:dict(entity=.5,field=.5) for m in p.MODES}
        summaries=p.evaluate(rows,th)
        self.assertTrue(p.gate(summaries))
        self.assertEqual(summaries['native']['total']['alias'],[16,16])
        self.assertEqual(summaries['literal']['total']['alias'],[0,16])
        shuffled=p.shuffle_labels(pairs)
        self.assertEqual(sum(shuffled),128)
        self.assertNotEqual(shuffled,[float(x['field_match']) for x in rows])
        with self.assertRaises(ValueError):p.summary(rows[:-1],'native',th['native'])

if __name__=='__main__':unittest.main()

