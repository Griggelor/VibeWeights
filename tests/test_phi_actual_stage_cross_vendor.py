import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_actual_stage_cross_vendor as p
class StageTest(unittest.TestCase):
    def test_exact_core(self):p.check()
    def test_first_difference(self):
        import torch
        x={'0.'+k:torch.ones(2) for k in p.old.ORDER};y=dict(x)
        self.assertIsNone(p.compare(x,y,0)['first_difference'])
        y['0.hidden']=torch.zeros(2);y['0.delta']=torch.zeros(2)
        self.assertEqual(p.compare(x,y,0)['first_difference'],'hidden')
        y['0.source']=torch.zeros(2)
        with self.assertRaises(RuntimeError):p.compare(x,y,0)
