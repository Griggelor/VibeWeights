import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_functional_distillation as p
class FunctionalDistillationTest(unittest.TestCase):
    def test_assignment_and_objective(self):
        import torch
        a=torch.arange(16,dtype=torch.float32).reshape(2,2,4)
        self.assertTrue(torch.equal(p.assigned(a,False),a))
        b=p.assigned(a,True)
        self.assertFalse(torch.equal(a,b))
        self.assertTrue(torch.equal(a.reshape(4,4).roll(2,dims=0).reshape_as(a),b))
        self.assertEqual(float(p.objective(a,a)),0.)
        self.assertAlmostEqual(float(p.objective(torch.zeros_like(a),a)),1.)
    def test_scope_and_schedule(self):
        self.assertEqual(len(p.TRAIN_SEEDS),32)
        self.assertEqual(len(p.TRAIN_ARMS),4)
        self.assertFalse(set(p.TRAIN_SEEDS)&set(p.HELD_SEEDS))
        self.assertFalse(set(p.TRAIN_SEEDS)&set(p.prev.CALIBRATION_SEEDS+p.prev.HELD_SEEDS))
if __name__=='__main__':unittest.main()
