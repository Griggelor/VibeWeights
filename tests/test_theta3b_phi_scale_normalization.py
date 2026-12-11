import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta3b_phi_scale_normalization as p

class ScaleNormalizationTest(unittest.TestCase):
    def test_scale_and_inverse(self):
        import math,torch
        s={k:torch.full(p.abi.custom.SCHEMA[k],.001*(i+1),dtype=torch.float32)
           for i,k in enumerate(p.abi.ORDER)}
        f=p.factors(s);t=p.transform(s,f);back=p.transform(t,f,inverse=True)
        self.assertEqual(tuple(t),p.abi.ORDER)
        for k,v in t.items():
            self.assertTrue(math.isclose(float(v.double().square().mean().sqrt()),1/math.sqrt(3*v.shape[-1]),rel_tol=1e-6))
            self.assertTrue(torch.allclose(s[k],back[k],rtol=1e-6,atol=0.))
        identity=p.transform(s,{k:1. for k in s})
        self.assertTrue(all(torch.equal(s[k],identity[k]) for k in s))
        self.assertTrue(all(float(v.flatten()[0])!=float(t[k].flatten()[0]) for k,v in s.items()))
    def test_invalid_scales_and_source(self):
        s=p.abi.template(.375)
        with self.assertRaises((ValueError,RuntimeError)):p.factors(p.abi.template(0.))
        f=p.factors(s);f[p.abi.ORDER[0]]=0.
        with self.assertRaises((ValueError,RuntimeError)):p.transform(s,f)

if __name__=='__main__':unittest.main()
