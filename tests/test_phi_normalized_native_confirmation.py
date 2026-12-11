import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_normalized_native_confirmation as p

class NormalizedConfirmationTest(unittest.TestCase):
    def test_scope_and_controls(self):
        self.assertEqual(set(p.PINS),{'a','b','a-control','b-control'})
        self.assertEqual(len(set(p.PROMPTS)),8)
        self.assertFalse(set(p.PROMPTS)&set(p.pilot.PROMPTS))
        self.assertEqual(len(p.ARMS),7)
        row={'arms':{k:{'tokens':[1]} for k in p.ARMS},'residual_error':{k:{'relative_l2':1.} for k in p.CANDIDATES}}
        row['arms']['original']['tokens']=[2]
        row['arms']['normalized']['tokens']=[2]
        row['residual_error']['direct']['relative_l2']=3.
        row['residual_error']['normalized']['relative_l2']=.6
        row['residual_error']['normalized-hybrid']['relative_l2']=.4
        s=p.summarize([row])
        self.assertEqual(s['original_distinct_free_rows'],1)
        self.assertEqual(s['distinctive_free_same_original']['normalized'],1)
        self.assertEqual(s['distinctive_free_same_original']['zero'],0)
        self.assertEqual(s['normalized_better_than_direct'],1)
        self.assertEqual(s['normalized_hybrid_better_than_normalized'],1)
if __name__=='__main__':unittest.main()
