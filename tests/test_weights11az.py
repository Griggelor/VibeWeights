import unittest
import numpy as np
from pathlib import Path
from tempfile import TemporaryDirectory
from vibeweights.language11az import fit,scores,options
from vibeweights.qwen11az import Qwen,rotate,norm,FILES
from vibeweights.reader11az import features,terms,Reader
from project11az import quantize


class TestWeights(unittest.TestCase):
    def test_invariance(self):
        reader=Reader()
        v=np.array([[0,0,0],[1,1,-1],[0.,3,8.],[2,-1,.1]])
        y=np.array([5,-2,1,1])
        a=np.array([1.,.04,5,50])
        self.assertTrue(np.allclose(features((v,y),reader.centers),
              features(((v*a[:,None])[::-1],(y/a)[::-1]),reader.centers)))

    def test_approximation(self):
        from meta11az import experiment
        run=experiment(7103)
        self.assertGreater(run['read']['r2'],.90)
        self.assertLess(run['mismatched']['r2'],0)
        self.assertLess(run['shuffled']['r2'],0)

    def test_head(self):
        rng=np.random.default_rng(77)
        x=rng.normal(size=(64,160))
        y=np.eye(9)[rng.integers(0,9,64)]
        m,h=fit(x,y)
        self.assertTrue(np.array_equal(scores(x,(m,h)).argmax(1),y.argmax(1)))
        codes,scale=quantize((x-m)@h)
        self.assertTrue(np.array_equal((codes*scale).argmax(1),y.argmax(1)))

    def test_position(self):
        rng=np.random.default_rng(42)
        x=rng.normal(size=(12,8,128))
        a=rng.uniform(size=(12,1,64))
        z=rotate(x,np.cos(a),np.sin(a))
        self.assertTrue(np.allclose(x,rotate(z,np.cos(a),-np.sin(a))))
        self.assertTrue(np.isfinite(norm(x*0,1)).all())

    def test_untrusted_files(self):
        with TemporaryDirectory() as temp:
            path=Path(temp)
            self.assertEqual(options(path),dict(full=False,compact=False))
            for name in FILES:
                (path/name).write_bytes(b'wrong')
            with self.assertRaises(ValueError):
                Qwen(path)

    def test_basis(self):
        x=np.array([[0.,0.],[1,1]])
        self.assertEqual(terms(x).shape,(2,15))
        self.assertTrue(np.allclose(terms(x)[1],1.))
