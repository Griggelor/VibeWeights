import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_native_matched_construction as m
class TestNativeMatchedGate(unittest.TestCase):
    def plan(self):
        return dict(contract=m.CONTRACT,enabled=False,aggregate=m.AGG,prior_audit=m.AUDIT,baseline=None,baseline_audit=None,
                    cohort_sha256=m.COHORT,retained_training_authorized=False,admission=False)
    def test_disabled_and_fail_closed(self):
        p=self.plan();self.assertFalse(m.gate(p));p['enabled']=True
        with self.assertRaises(RuntimeError):m.gate(p)
    def test_no_training_authorization(self):
        p=self.plan();p['retained_training_authorized']=True
        with self.assertRaises(RuntimeError):m.gate(p)
    def test_absolute_positive_control_required(self):
        s=dict(templates={str(i):dict(total=8,paired=7) for i in range(3)},positive_control_pass=True)
        m.positive(s);s['templates']['1']['paired']=6
        with self.assertRaises(RuntimeError):m.positive(s)
    def test_immutable_helpers(self):
        p,enabled=m.check();self.assertIs(enabled,p['enabled'])
if __name__=='__main__':unittest.main()
