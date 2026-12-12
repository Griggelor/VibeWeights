import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_frozen_descriptive_assessment as p

class AuditTest(unittest.TestCase):
    def test_fixed_cohort_and_counts(self):
        p.check_sources()
        for split,n in [('validation',16),('held',20)]:
            rows=p.cohort(split)
            self.assertEqual(len(rows),n)
            self.assertEqual([r for i in p.SHARDS for r in p.shard_rows(split,i)],rows)
        with self.assertRaises(RuntimeError):p.shard_rows('held',4)

    def test_generation_and_forced_receipts(self):
        o=dict(input_tokens=[1,2],tokens=[3,0],text='red.',terminated=True,processed_tokens=5)
        p.generation(o,[0]);self.assertTrue(p.correct(o,'red'))
        with self.assertRaises(RuntimeError):p.generation(dict(o,processed_tokens=4),[0])
        f={'red':dict(tokens=[3,0],steps=[dict(logp=-1.,rank=1,margin=0.,logit=2.),dict(logp=-1.,rank=1,margin=0.,logit=3.)],logp=-2.),
           'blue':dict(tokens=[4,0],steps=[dict(logp=-2.,rank=2,margin=-1.,logit=1.),dict(logp=-1.,rank=1,margin=0.,logit=3.)],logp=-3.)}
        targets={'red':[3,0],'blue':[4,0]}
        p.forced(f,targets)
        f['blue']['logp']=-2.
        with self.assertRaises(RuntimeError):p.forced(f,targets)
