import json
from pathlib import Path
import tempfile
import unittest
import numpy as np
from vibeweights.ground11av import Tools, Hand, Context, basis, from_images, good, language
from vibeweights.campus11au import seal, write, read

class Grounding(unittest.TestCase):
    def setUp(self):
        self.r=np.random.default_rng(1284)
        self.x=self.r.integers(1,10,(256,4)).astype(float)
        self.y=self.x[:,0]*self.x[:,1]+self.x[:,2]*self.x[:,3]
        self.z=basis(self.x)
        self.t=Tools(np.zeros((1,self.z.shape[1])))

    def test_discovers(self):
        k=self.t.teach('zwei Platten',self.x[:64],self.y[:64])
        self.assertEqual(k,1)
        self.assertTrue(good(self.t.solve(k,self.x[64:]),self.y[64:]).all())

    def test_uses_existing(self):
        self.t.teach('eins',self.x,self.y)
        self.t.teach('zwei',self.x[::-1],self.y[::-1])
        self.assertEqual(len(self.t.w),2)
        self.assertTrue((self.t.w[0]==0).all())

    def test_unsolved(self):
        self.assertIsNone(self.t.explain(self.x[:8],self.y[:8]))
        self.assertIsNone(self.t.explain(self.x,self.r.random(256)))
        self.assertIsNone(self.t.infer('fremd'))
        self.assertTrue(np.isnan(self.t.solve(None,self.x)).all())

    def test_language(self):
        self.t.cues={'Zwei Platten':0,'Rechteck Fläche':1}
        self.assertEqual(self.t.infer('Wie groß sind beide Platten'),0)
        self.assertEqual(language('ABZUG'),language('Abzug'))

    def test_ambiguous(self):
        self.t.cues={'Platte':0,'Steine':1}
        self.assertIsNone(self.t.infer('Platte Steine'))

    def test_images(self):
        noisy=self.x.copy()
        noisy[:20,1]=7
        w=from_images(noisy,self.y)
        self.assertIsNotNone(w)
        self.assertTrue(good(self.z@w,self.y).all())
        self.assertIsNone(from_images(self.x,self.r.permutation(self.y)))

    def test_context(self):
        xs={'video':np.eye(3),'words':np.eye(3)[[1,2,1]]}
        c=Context(xs)
        self.assertIsNone(c.route(0))
        c.remember(0,21)
        c.remember(1,22)
        self.assertEqual(c.route(2,'words'),21)
        self.assertEqual(c.route(1,'video'),22)
        err=c.errors.copy()
        c.remember(1,33)
        np.testing.assert_array_equal(err,c.errors)
        self.assertEqual(c.memory[1],22)

    def test_hand_resume(self):
        h=Hand(166)
        x=self.r.random((16,196))
        y=self.r.integers(10,size=16)
        for _ in range(65):
            h.practice(x,y)
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'state.npz'
            v=write(f,*h.save())
            with self.assertRaises(FileExistsError):
                write(f,*h.save())
            with self.assertRaises(ValueError):
                read(f,'wrong')
            q=Hand.load(*read(f,v))
        h.practice(x,y)
        q.practice(x,y)
        self.assertEqual(seal(*h.save()),seal(*q.save()))


    def test_followup_snapshot_is_independent(self):
        import sys
        from unittest.mock import patch
        from types import SimpleNamespace
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
        try:
            import continue11av as mod
            p=SimpleNamespace(count=5,errors=[7,4,64])
            with patch.object(mod,'MORE',{}),patch.object(mod,'final',return_value={}):
                result=mod.check(p)
            p.errors[0]+=1
            self.assertEqual(result['readback'],[7,4,64])
        finally:
            sys.path.pop(0)

if __name__=='__main__':
    unittest.main()
