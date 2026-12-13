"""Synthetic negative checks; no native model or artifact downloads."""
import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_greedy_saved_arrays as a

class AuditTests(unittest.TestCase):
    def test_bf16_ties_to_even(self):
        v=np.array([1.00390625,1.01171875,-1.00390625],dtype=np.float32)
        np.testing.assert_array_equal(a.bf(v),np.array([1.,1.015625,-1.],dtype=np.float32))
    def test_cap_detects_violation(self):
        h=np.ones((1,2,4),dtype=np.float32)
        self.assertTrue(a.cap(h,h*1.125))
        self.assertFalse(a.cap(h,h*1.126))
    def test_greedy_receipts_fail_on_wrong_argmax(self):
        logits=np.zeros((1,200064),dtype=np.float32)
        logits[0,1291]=1.
        tensors={'x.greedy.first.logits':logits}
        receipt=dict(tokens=[1291],terminated=False,exact_target=False,blocked_reason=None)
        self.assertEqual(a.greedy(tensors,'x',receipt,[1291,200020],[200020]),[1291])
        with self.assertRaises(RuntimeError):
            a.greedy(tensors,'x',dict(receipt,tokens=[18]),[1291,200020],[200020])
        with self.assertRaises(RuntimeError):
            a.greedy(tensors,'x',dict(receipt,exact_target=True),[1291,200020],[200020])
    def test_no_tokens_for_blocked_prefix(self):
        self.assertEqual(a.greedy({},'x',dict(tokens=[],terminated=False,exact_target=False,blocked_reason='prefix-boundary-mismatch'),[1291,200020],[200020]),[])
    def test_stable_first_argmax_tie(self):
        logits=np.zeros((1,200064),dtype=np.float32)
        logits[0,5]=logits[0,7]=1.
        with self.assertRaises(RuntimeError):
            a.greedy({'x.greedy.first.logits':logits},'x',dict(tokens=[7],terminated=False,exact_target=False,blocked_reason=None),[7,200020],[200020])
if __name__=='__main__': unittest.main()
