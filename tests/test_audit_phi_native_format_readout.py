import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_native_format_readout as a
class FormatFixture(unittest.TestCase):
    def test_relative_preference_not_absolute(self):
        l=np.zeros(200064,dtype=np.float32);l[1]=5.;l[2]=3.;l[3]=2.
        m=a.metric(l,2,3);self.assertEqual(m['target_rank'],2);self.assertEqual(m['label_margin'],1.);self.assertEqual(m['target_gap'],-2.);self.assertFalse(m['label_first'])
    def test_competition_rank_tie_not_argmax(self):
        l=np.zeros(200064,dtype=np.float32);l[1]=l[2]=3.
        m=a.metric(l,2,1);self.assertEqual(m['target_rank'],1);self.assertEqual(m['label_margin'],0.);self.assertEqual(m['top_ties'],2);self.assertFalse(m['target_first'])
    def test_greedy_receipt_corruption(self):
        l=np.zeros((1,200064),dtype=np.float32);l[0,2]=3.
        a.readout({'x.first.logits':l},'x',dict(tokens=[2],terminated=True,blocked_reason=None),[2])
        with self.assertRaises(RuntimeError):a.readout({'x.first.logits':l},'x',dict(tokens=[1],terminated=True,blocked_reason=None),[2])
if __name__=='__main__':unittest.main()
