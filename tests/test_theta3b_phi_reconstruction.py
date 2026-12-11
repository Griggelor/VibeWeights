import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta3b_phi_reconstruction as p

class ReconstructionTest(unittest.TestCase):
    def test_derangement(self):
        import torch
        order=p.abi.ORDER
        vectors={k:torch.full((512,),float(i+1)) for i,k in enumerate(order)}
        a,m=p.assignments(vectors)
        self.assertEqual(list(a['correct']),list(order))
        self.assertEqual(set(m['permuted'].values()),set(order))
        for k in order:
            self.assertNotEqual(k,m['permuted'][k])
            self.assertTrue(torch.equal(a['permuted'][k],vectors[m['permuted'][k]]))
        with self.assertRaises((ValueError,RuntimeError)):
            p.assignments(dict(list(vectors.items())[:-1]))

    def test_zero_and_relative_error(self):
        import torch
        a=torch.tensor([1.,2.])
        self.assertEqual(p.error(a,a)['relative_l2'],0.)
        self.assertEqual(p.error(a,torch.zeros_like(a))['relative_l2'],1.)
        self.assertIsNone(p.error(torch.zeros_like(a),a)['relative_l2'])

    def test_schema_template_order(self):
        self.assertEqual(tuple(p.abi.template(0.)),p.abi.ORDER)
        self.assertEqual(tuple(p.abi.template(.375)),p.abi.ORDER)

if __name__=='__main__':unittest.main()
