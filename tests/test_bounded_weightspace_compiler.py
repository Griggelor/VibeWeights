import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import bounded_weightspace_compiler as m
class TestCompiler(unittest.TestCase):
    def setUp(self):
        self.W=np.diag([3.,2.,1.]).astype(np.float32)
        self.u=np.array([1.,0.,0.],np.float32)
        self.material={'base':self.W,'u':self.u,'v':self.u.copy(),'delta':self.W.copy()}
    def test_attenuation_and_immutability(self):
        p=dict(op='attenuate-output',base='base',direction='u',strength=.5)
        before=m.digest(self.W);d,r=m.compile_delta(p,self.material,2.)
        np.testing.assert_array_equal(d,np.diag([-1.5,0,0]))
        self.assertEqual(m.digest(self.W),before);self.assertEqual(r['delta_sha256'],m.digest(d))
        self.assertFalse(r['admission']);self.assertFalse(r['live_write'])
        p['op']='attenuate-input'
        np.testing.assert_array_equal(m.compile_delta(p,self.material,2.)[0],d)
    def test_outer_and_svd(self):
        p=dict(op='outer-product',base='base',left='u',right='v',strength=.5)
        d,_=m.compile_delta(p,self.material,2.)
        np.testing.assert_array_equal(d,np.diag([1,0,0]))
        q=dict(op='truncate-delta',base='base',delta='delta',rank=2,strength=1.)
        np.testing.assert_allclose(m.compile_delta(q,self.material,4.)[0],np.diag([3,2,0]))
    def test_reject_unsafe_and_budget(self):
        p=dict(op='attenuate-output',base='base',direction='u',strength=1.)
        with self.assertRaises(ValueError):m.compile_delta(p,self.material,2.)
        for k,v in [('op','exec'),('direction','../weights'),('strength',float('nan')),('strength',True),('extra','code')]:
            with self.assertRaises(ValueError):m.compile_delta({**p,k:v},self.material,4.)
        bad={**self.material,'u':np.array([np.nan,0,0],np.float32)}
        with self.assertRaises(ValueError):m.compile_delta(p,bad,4.)
        bad={**self.material,'delta':np.eye(3,dtype=np.float32)}
        with self.assertRaises(ValueError):m.compile_delta(dict(op='truncate-delta',base='base',delta='delta',rank=1,strength=1.),bad,4.)
    def test_contrast(self):
        p=np.array([[4,0],[2,0]],np.float32);n=-p
        np.testing.assert_array_equal(m.contrast_direction(p,n),np.array([1,0]))
        with self.assertRaises(ValueError):m.contrast_direction(p,p)
if __name__=='__main__':unittest.main()
