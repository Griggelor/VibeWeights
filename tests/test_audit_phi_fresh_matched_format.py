import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_fresh_matched_format as m

class TestIndependentFreshAudit(unittest.TestCase):
    def test_disabled_gate(self):
        p=dict(contract=m.CONTRACT,scope='disabled',source_blob=m.SOURCE_BLOB,pre=None,final=None)
        self.assertFalse(m.check_plan(p))
        p['scope']='final'
        with self.assertRaises(RuntimeError):m.check_plan(p)
    def test_actual_prefix_not_oracle(self):
        a=np.zeros((1,200064),np.float32);b=a.copy();a[0,1291]=1;b[0,200020]=1
        arr={'x.0.logits':a,'x.1.logits':b};g=dict(prompt_tokens=[3,4],prefixes=[[3,4],[3,4,1291]],tokens=[1291,200020],terminated=True)
        used=set();self.assertEqual(m.greedy(arr,'x',g,used),[1291,200020]);self.assertEqual(used,set(arr))
        g['prefixes'][1][-1]=18789
        with self.assertRaises(RuntimeError):m.greedy(arr,'x',g,set())
    def test_early_eos_and_extra_rows(self):
        x=np.zeros((1,200064),np.float32);x[0,200020]=1
        g=dict(prompt_tokens=[3],prefixes=[[3]],tokens=[200020],terminated=True)
        self.assertEqual(m.greedy({'x.0.logits':x},'x',g,set()),[200020])
        with self.assertRaises(RuntimeError):m.independent_summary([],{'extra':x})
if __name__=='__main__':unittest.main()
