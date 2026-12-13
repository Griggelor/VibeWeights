import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_rule_causal_diagnosis as p


class DiagnosticTest(unittest.TestCase):
    def test_cohort(self):
        rows=p.cohort()
        self.assertEqual([len(x) for x in rows.values()],[24,8,8])
        ids=[r['id'] for v in rows.values() for r in v]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertTrue(all(r['labels']['a']!=r['labels']['b'] for v in rows.values() for r in v))

    def test_teacher_forcing_causal(self):
        calls=[]
        def score(ids):
            calls.append(ids)
            return len(ids)
        def measure(s,t):
            return {'logp':-s*t}
        r=p.forced_target((1,2),(3,4,5),2,score,measure)
        self.assertEqual(calls,[(1,2,3),(1,2,3,4)])
        self.assertEqual(r['logp'],-38)
        self.assertEqual(r['tokens'],[3,4,5])

    def test_empty_target_rejected(self):
        with self.assertRaises((ValueError,RuntimeError)):
            p.forced_target((1,),(),None,None,None)

    def test_inverted_pair_and_control(self):
        row=p.cohort()['practice'][0]
        arms={}
        for arm in p.original.ARMS:
            scores={w:-5. for w in p.original.WORDS}
            if arm in ('a','b'):
                scores[row['labels'][arm]]=-1.
            arms[arm]={'free':{'tokens':[0],'text':'unknown','terminated':True},
                'forced':{w:{'tokens':[1,2],'steps':[{'rank':3}],'logp':v} for w,v in scores.items()},
                'delta':{'max_abs':0.,'rms':0.}}
        s=p.summarize({'practice':[dict(**row,arms=arms)]})['practice']
        self.assertEqual(s['paired_likelihood'],1)
        self.assertEqual(s['control_paired_likelihood'],0)
        self.assertEqual(s['paired_free'],0)


if __name__=='__main__':
    unittest.main()
