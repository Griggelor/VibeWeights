import sys,unittest
from pathlib import Path
import numpy as np
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import probe_phi_same_host_sequence_fit as a
import probe_phi_sequence_dense_fit as prev
from test_phi_saved_fit_functional import SuffixFixture

class SameHostFixture(unittest.TestCase):
    def test_helpers_unchanged(self):
        for name in ('fit','observe_features','preflight','measure_fit','displacement_metrics'):
            self.assertIs(getattr(a,name),getattr(prev,name))
    def test_local_gate_only_historical_feature_not_required(self):
        c=dict(native=True,actual=True,source=True,logits=True,weight_exact=True,feature_exact=False,delta=False)
        self.assertTrue(a.eligible_local(c,True,True,1.,1.))
        for k in ('native','actual','source','logits','weight_exact'):
            self.assertFalse(a.eligible_local(dict(c,**{k:False}),True,True,1.,1.))
        self.assertFalse(a.eligible_local(c,False,True,1.,1.))
        self.assertFalse(a.eligible_local(c,True,False,1.,1.))
        self.assertFalse(a.eligible_local(c,True,True,1.,2.))
    def test_native_repeat(self):
        _,adapter,t=SuffixFixture().make_native_fixture();ids=(1,2,3);target=(4,12)
        base,H=a.observe_features(t,adapter,ids,target);again,G=a.observe_features(t,adapter,ids,target)
        self.assertTrue(a.capture_repeat_exact(base,H,again,G))
        self.assertFalse(a.capture_repeat_exact(base,H,again,G+1))
        self.assertFalse(a.capture_repeat_exact(base,H,dict(again,loss=again['loss']+1),G))
    def test_gate_scope(self):
        p,enabled=a.check();self.assertEqual(enabled,a.gate(p))
        with self.assertRaises(RuntimeError):a.gate(dict(p,qualified=True,independent_audit=None))
        with self.assertRaises(RuntimeError):a.gate(dict(p,retained_training_authorized=True))
        with self.assertRaises(RuntimeError):a.gate(dict(p,original=dict(p['original'],id=1)))
if __name__=='__main__':unittest.main()
