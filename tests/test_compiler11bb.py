import unittest
import numpy as np
from pathlib import Path
import json
from vibeweights.transfer11bb import discover,grid,NeuronReader,choose,from_behavior,evaluate,rmse
from vibeweights.compiler11bb import note,measurement,verify_child,arguments,series,trip
from vibeweights.child11ba import Child
from documents11bb import D


class Transfer(unittest.TestCase):
    def setUp(self):
        self.rng=np.random.default_rng(85624)
        self.w=self.rng.uniform(-1,1,(51,3))
        self.v=self.rng.normal(size=51)
        self.points=self.rng.uniform(-1,1,(31,2))

    def test_blind_layout_convention(self):
        x=self.points
        y=np.sin((x[:,::-1]*[1,-1]*np.pi)@self.w[:,:2].T+self.w[:,2])@self.v
        found=discover([self.v,self.w.T],x,y)
        self.assertEqual(found[0],'sin')
        self.assertAlmostEqual(found[-1],np.pi)
        self.assertTrue(np.allclose(np.sin(x@found[1][:,:2].T+found[1][:,2])@found[2],y))
        self.assertIsNone(discover([self.v,self.w],x,y+.2))
        self.assertIsNone(discover([self.v,self.w],x,np.zeros(len(y))))

    def test_ambiguous(self):
        self.w[:]=0
        y=np.zeros(len(self.points))
        self.assertIsNone(discover([self.w,self.v],self.points,y))

    def test_unseen_reader(self):
        p=self.rng.permutation(len(self.w))
        r=NeuronReader()
        c=r.read(self.w,self.v)
        self.assertTrue(np.allclose(r.read(self.w[p],self.v[p]),c))
        x=self.points
        self.assertLess(rmse(evaluate(c,x)-np.sin(x@self.w[:,:2].T+self.w[:,2])@self.v),1.e-5)
        self.assertAlmostEqual(series(c.tolist(),*x[0]),evaluate(c,x[:1])[0])
        with self.assertRaises(ValueError):
            r.read(100*self.w,self.v)

    def test_deny_wrong_transfer(self):
        c=from_behavior(lambda x:x[:,0]+x[:,1],6)
        self.assertIsNone(choose([('bad',c,36)],self.points,np.zeros(len(self.points))))
        self.assertEqual(choose([('good',c,36)],self.points,self.points.sum(1))[1],'good')

    def test_frozen_parent(self):
        raw=(D.parent/'assimilation11ba/protected.json').read_bytes()
        parent=Child(json.loads(raw))
        ext=json.loads((D/'extension.json').read_bytes())
        self.assertEqual(len(verify_child(ext,parent,raw)['additional']),4)
        with self.assertRaises(ValueError):
            verify_child(ext,parent,raw+b' ')
        ext['additional'][next(iter(parent.skills))]=[[0]]
        with self.assertRaises(ValueError):
            verify_child(ext,parent,raw)

    def test_note(self):
        rule=json.loads((D/'extension.json').read_bytes())['reader']
        w=note('Y Minus 17 %',rule)
        self.assertAlmostEqual(measurement(w,[0,1,0]),.17)
        self.assertAlmostEqual(measurement(w,[0,-1,0]),.83)
        with self.assertRaises(ValueError):
            measurement(w,[.8,.8,0])
        for bad in ['Y Plus Minus 17 %','Y Z Plus 10 %','X Minus','Y Plus 55 %','U Plus 10 %']:
            with self.assertRaises(ValueError):
                note(bad,rule)

    def test_units(self):
        self.assertEqual(arguments([45,90],'angles','degrees'),(.25,.5))
        self.assertEqual(arguments([np.pi/2,.5],'strength','rad'),(.5,0))
        with self.assertRaises(ValueError):
            arguments([0,5],'strength','degrees')
        with self.assertRaises(ValueError):
            arguments([0,5],'strength','unknown')

    def test_motion(self):
        y={'w':[5,3],'prefix':.1}
        self.assertAlmostEqual(trip(y,2.1),11.4)
        with self.assertRaises(ValueError):
            trip(y,-1)
