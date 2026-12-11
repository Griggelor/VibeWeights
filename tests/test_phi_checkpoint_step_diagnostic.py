import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_checkpoint_step_diagnostic as p
class StepDiagnosticTest(unittest.TestCase):
    def test_exact_core(self):p.check_core()
    def test_recursive_receipt_differences(self):
        a={'receipt':{'gradient_norm':1.0,'loss_before':2.0},'after':'a','tokens':[1,2]}
        b={'receipt':{'gradient_norm':1.0000001,'loss_before':2.0},'after':'b','tokens':[1,3]}
        self.assertEqual(p.differences(a,a),[])
        self.assertEqual([x['field'] for x in p.differences(a,b)],['after','receipt.gradient_norm','tokens[1]'])
        self.assertEqual(p.differences(1,1.0)[0]['field'],'')
