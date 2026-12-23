import unittest
import numpy as np
from vibeweights.assimilate11ba import read_osc,predict,acquire,retain,decide
from vibeweights.child11ba import Child
from quantum11ba import simulator,matrices,osc
from study11ba import D,load,teachers


class Assimilation(unittest.TestCase):
    def setUp(self):
        self.rng=np.random.default_rng(625)

    def test_density(self):
        x=self.rng.uniform(-1,1,(64,2))
        np.testing.assert_allclose(simulator(x),matrices(x),atol=1.e-12)
        self.assertAlmostEqual(matrices(np.array([[.25,1.]]))[0,7],2**1.5)

    def test_translation(self):
        w=np.array([[1,-2,1,-.4],[-1,2,1,.6],[0,0,2,.1],[0,-3,0,.2]],float)
        y=self.rng.normal(size=len(w))
        x=self.rng.uniform(-1,1,(30,2))
        for p in (np.arange(len(w)),self.rng.permutation(len(w))):
            spec=dict(type='osc',weights=read_osc(w[p],y[p]))
            np.testing.assert_allclose(predict(spec,x),osc(x,w)@y,atol=1.e-12)
        with self.assertRaises(ValueError):
            read_osc(w*.5,y)

    def test_refuse_all(self):
        x=self.rng.uniform(-1,1,(32,2))
        h=[('osc',np.array([[1.,0.,0.,0.]]),np.array([100.]))]
        y=simulator(x)[:,[0]]
        got,log=acquire([h],None,x,y,x,y,1,self.rng)
        self.assertFalse(got)
        self.assertIsNone(log[0]['chosen'])

    def test_gap_drives_choice(self):
        x=self.rng.uniform(-1,1,(64,2))
        h=[('osc',np.array([[1.,0.,0.,0.]]),np.array([1.]))]
        a=osc(x,h[0][1])
        for i in [0,1]:
            y=np.zeros((len(x),2))
            y[:,i]=a[:,0]
            kept,_=acquire([h,h],None,x[:24],y[:24],x[24:],y[24:],1,self.rng)
            self.assertEqual(list(kept),[i])

    def test_budget(self):
        calls=[]
        def ask(arm,i):
            calls.append(i)
            return np.array([-.1,.1])
        k=np.eye(13)
        labels=np.eye(2)[[0,1,1]]
        log=decide(k,labels,ask,{'one':[3,4]},5,self.rng)
        self.assertEqual(len(set(calls)),5)
        self.assertEqual(calls,[v['index'] for v in log])
        with self.assertRaises(ValueError):
            decide(k,labels,ask,{'one':[3,4]},11,self.rng)

    def test_reject_on_tie(self):
        alpha,_=retain(np.eye(6),np.eye(3),[0,1,2],np.eye(3))
        self.assertEqual(alpha,0.)

    def test_checkpoint(self):
        saved=load(D/'protected.json')
        self.assertEqual(set(saved),{'format','lexicon','names','parent','skills'})
        child=Child(saved)
        self.assertEqual(len(child.skills),8)
        self.assertEqual(child.choose('🤔'),-1)
        self.assertAlmostEqual(child.calculate(child.choose('CHSH'),.25,1),2**1.5,places=4)
        self.assertIsNone(child.calculate(child.choose('Reinheit nach Dephasierung'),0,0))
        with self.assertRaises(ValueError):
            child.calculate(45,float('nan'),0)
        with self.assertRaises(ValueError):
            Child(dict(saved,lexicon=saved['lexicon'][:100]))

    def test_cache(self):
        self.assertEqual(set(teachers()),{'qwen','e5'})
