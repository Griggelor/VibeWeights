import sys
import types
from pathlib import Path
from unittest.mock import patch
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta3b_compact_latent_refinement as p


class CompactTest(unittest.TestCase):
    def test_exact_prefix_and_noncontiguous_rejected(self):
        import torch
        from collections import namedtuple
        W=namedtuple('Window','tokens mask pos signals')
        fake=types.ModuleType('theta.windowing');fake.Window=W
        mask=torch.tensor([[True,True],[True,False],[False,False],[False,False]])
        w=W(torch.arange(8).reshape(4,2),mask,torch.arange(12).reshape(4,3),{'lape':torch.ones(4,512)})
        with patch.dict(sys.modules,{'theta.windowing':fake}):
            result=p.compact_window(w)
            self.assertEqual(tuple(result.tokens.shape),(2,2))
            self.assertEqual(int(result.mask.sum()),3)
            self.assertTrue(torch.equal(result.pos,w.pos[:2]))
            with self.assertRaises(ValueError):p.compact_window(w._replace(mask=mask[[0,2,1,3]]))

    def test_new_cohorts(self):
        import torch
        ids=[]
        for s in p.COHORT:
            x,y=p.data(s)
            self.assertEqual(tuple(x.shape),(300,3,16,16))
            self.assertEqual(torch.bincount(y).tolist(),[30]*10)
            ids.append(p.ref.vector_digest(x))
        self.assertEqual(len(set(ids)),2)


if __name__=='__main__':unittest.main()
