import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_matched_contrastive_training as p

class MatchedTrainingTest(unittest.TestCase):
    def test_schedule_and_balanced_targets(self):
        rows=p.task.cohort('practice')
        s=p.schedule(rows)
        self.assertEqual(len(s),32)
        self.assertEqual(s,p.schedule(rows))
        for epoch in (0,1):
            self.assertEqual({r['id'] for e,r in s if e==epoch},{r['id'] for r in rows})
        for arm in p.ARMS:
            self.assertEqual(sum(p.targets(r,arm)[0]=='red' for r in rows),8)
            self.assertTrue(all(a!=b for a,b in (p.targets(r,arm) for r in rows)))
    def test_fail_closed_missing_final_pins(self):
        m=p.read(p.MANIFEST)
        m['qualified']=False
        for k in ('baseline','diagnostic'):
            m[k]['artifact_id']=None;m[k]['cold_sha256']=None
        self.assertFalse(p.gate(m))
        m['qualified']=True
        with self.assertRaises(RuntimeError):p.gate(m)

if __name__=='__main__':unittest.main()
