import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_stable_spatial_competence as p


class SpatialTest(unittest.TestCase):
    def test_cohorts(self):
        import torch
        ids=[]
        for s,c in p.COHORT.items():
            x,y=p.data(s)
            self.assertEqual(tuple(x.shape),(c['per_class']*10,3,16,16))
            self.assertEqual(torch.bincount(y).tolist(),[c['per_class']]*10)
            self.assertTrue(torch.equal(x,p.data(s)[0]))
            ids.append(p.ref.vector_digest(x))
        self.assertEqual(len(set(ids)),3)

    def test_independent_source_initialization(self):
        a,b=p.SOURCE_SEEDS
        self.assertEqual(p.ref.state_digest(p.model(a).state_dict()),p.ref.state_digest(p.model(a).state_dict()))
        self.assertNotEqual(p.ref.state_digest(p.model(a).state_dict()),p.ref.state_digest(p.model(b).state_dict()))
        self.assertEqual({k:tuple(v.shape) for k,v in p.model(a).state_dict().items()},p.trained.SCHEMA)

    def test_fixed_cosine_schedule(self):
        self.assertAlmostEqual(p.learning_rate(0),p.LR)
        self.assertAlmostEqual(p.learning_rate(p.STEPS-1),p.LR_FLOOR)
        self.assertTrue(all(p.learning_rate(i)>=p.learning_rate(i+1) for i in range(p.STEPS-1)))
        with self.assertRaises(ValueError):p.learning_rate(p.STEPS)

    def test_gate(self):
        def row(o,a):return {'original':{'accuracy':o},'reconstructed':{'accuracy':a}}
        self.assertTrue(p.retention(row(.99,.94)))
        self.assertFalse(p.retention(row(.99,.93)))
        self.assertFalse(p.retention(row(.94,.94)))


if __name__=='__main__':unittest.main()
