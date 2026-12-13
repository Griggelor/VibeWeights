import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_absolute_objective as a
class AuditFixture(unittest.TestCase):
    def test_sources(self):a.sources()
    def test_budget(self):
        h=np.ones((1,2,3072));g=np.ones_like(h);g[:,1:]=0
        d=a.dense(h,h,g,1,'descent',.5)
        self.assertTrue((d[0,0]<0).all());self.assertEqual(np.count_nonzero(d[:,1:]),0)
        self.assertAlmostEqual(float(a.norm(d[0,0].astype(np.float64))),float(a.norm(h[0,0])*.125*.5))
    def test_metrics(self):
        v=np.array([[0x4040,0x4000,0x4000,0x3f80]],dtype='<u2')
        m=a.metrics(v,2,0);self.assertEqual(m['target_rank_min'],2);self.assertEqual(m['target_ties'],2);self.assertFalse(m['target_top1'])
if __name__=='__main__':unittest.main()
