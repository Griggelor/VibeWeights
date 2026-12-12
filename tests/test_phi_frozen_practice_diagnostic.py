import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_frozen_practice_diagnostic as p
class PracticeTest(unittest.TestCase):
    def test_scope_and_exact_prerequisite(self):
        p.check()
        rows=[dict(id=f'practice-0-{i}',kind='rule') for i in range(16)]
        self.assertEqual([x for i in p.SHARDS for x in p.fixed(rows,i)],rows)
        for bad in (rows[:-1], [dict(id=f'held-0-{i}',kind='rule') for i in range(16)], [rows[0]]*16):
            with self.assertRaises(RuntimeError):p.fixed(bad,0)
    def test_corrupted_targets_distinct(self):
        rows=[]
        for i in range(16):
            label='red' if i%2==0 else 'blue';other='blue' if label=='red' else 'red'
            targets={'a':label,'b':other};ctrl=dict(a=other,b=label)
            o=dict(text=label,tokens=[1],terminated=True)
            rows.append(dict(id=f'practice-0-{i}',labels=targets,controls=ctrl,
                arms={k:dict(o) for k in ('base','zero',*p.KEYS)},
                forced={k:{label:{'logp':-1.},other:{'logp':-2.}} for k in ('base','zero',*p.KEYS)}))
        r=p.summarize(rows)
        self.assertEqual(r['ce-a']['free_correct'],16)
        self.assertEqual(r['ce-a-control']['free_correct'],0)
        self.assertEqual(r['ce-a-control']['uncorrupted_free_correct'],16)
        self.assertEqual(r['ce-a']['mean_margin_delta'],0.)
