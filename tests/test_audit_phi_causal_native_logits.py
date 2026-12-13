import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_causal_native_logits as a
class NativeLogitFixture(unittest.TestCase):
    def test_relative_not_absolute(self):
        l=np.zeros(200064,dtype=np.float32);l[1]=5.;l[2]=3.;l[3]=2.
        m=a.metric(l,2,3);self.assertEqual(m['rank'],2);self.assertEqual(m['margin'],1.);self.assertFalse(m['label'])
    def test_tied_rank(self):
        l=np.zeros(200064,dtype=np.float32);l[1]=l[2]=3.
        m=a.metric(l,2,1);self.assertEqual(m['rank'],1);self.assertEqual(m['ties'],2);self.assertFalse(m['first'])
    def test_logp_shift_invariance(self):
        l=np.zeros(200064,dtype=np.float32);l[2]=3.
        self.assertAlmostEqual(a.logp(l,2),a.logp(l+4,2));self.assertGreater(a.logp(l,2),a.logp(l,1))
    def test_reject_bad_argmax(self):
        l=np.zeros((1,200064),dtype=np.float32);l[0,2]=3.
        with self.assertRaises(RuntimeError):a.first_logits({'x.first.logits':l},'x',dict(tokens=[1],terminated=True,blocked_reason=None),[2])
if __name__=='__main__':unittest.main()
