import unittest
from hashlib import sha256
import numpy as np
from vibeweights import expert11bn as ex
from vibeweights import population11bn as pop
from vibeweights.sensor11bm import Sensor,assimilate,unpack


class Experts(unittest.TestCase):
    def setUp(self):
        rng=np.random.default_rng(451)
        self.base=unpack(assimilate((rng.normal(size=(480,80)),np.zeros(80),
                                    np.zeros((80,10)),np.eye(10)[0])))
        self.a=np.zeros((8,480))
        self.a[:,0]=np.linspace(.1,2,len(self.a))
        self.b=-self.a

    def head(self,gate,digit):
        ear=Sensor((*self.base.weights[:3],np.eye(10,dtype=np.float32)[digit]))
        return ex.Specialist(self.base,ear,gate)

    def test_selective_withdrawal_and_independent_oracle(self):
        g=ex.boundary(self.a,self.b)
        left,right=self.head(g,1),self.head(-g,2)
        p=pop.Population(self.base)
        first=p.add(left)
        both=np.vstack((self.a,self.b,np.zeros((1,480))))
        one=p.encode()
        second=p.add(right)
        matched=p.encode()
        self.assertEqual(len(matched)-len(one),5164)
        scores,owners=p.predict(both)
        self.assertEqual(list(owners),[first]*8+[second]*8+[None])
        self.assertEqual(scores.argmax(1).tolist(),[1]*8+[2]*8+[0])
        later=pop.Population.decode(matched)
        later.forget(first)
        self.assertEqual(later.predict(both)[0].argmax(1).tolist(),[0]*8+[2]*8+[0])
        later.add(left)
        self.assertEqual(later.encode(),matched)
        later.forget(second)
        self.assertEqual(later.encode(),one)
        with self.assertRaises(ValueError):
            later.forget(second)
        self.assertEqual(later.encode(),one)

    def test_order_and_damage(self):
        gate=ex.boundary(self.a,self.b)
        model=self.head(gate,1)
        blob=model.encode()
        self.assertEqual(len(blob),28316)
        self.assertTrue(ex.Specialist.decode(blob).choose(self.a).all())
        p=pop.Population(self.base)
        p.add(model)
        with self.assertRaises(ValueError):
            p.add(model)
        p.add(self.head(gate,2))
        x=np.vstack((self.a,self.b))
        self.assertEqual(p.predict(x)[1],p.predict(x[::-1])[1][::-1])
        self.assertEqual(p.predict(x)[1][0],min(p.keys))
        for record,restore in ((blob,ex.Specialist.decode),(p.encode(),pop.Population.decode)):
            with self.assertRaises(ValueError):
                restore(record[:-1])
            body=record[:-36]+np.array([np.nan],dtype='<f4').tobytes()
            with self.assertRaises(ValueError):
                restore(body+sha256(body).digest())

    def test_membership_is_independent_of_sample_count(self):
        g=ex.boundary(self.a,self.b)
        np.testing.assert_allclose(g,ex.boundary(np.repeat(self.a,3,axis=0),self.b),atol=1.e-6)
        np.testing.assert_allclose(-g,ex.boundary(self.b,self.a),atol=1.e-6)
        model=self.head(ex.boundary(self.a,self.a),1)
        self.assertFalse(model.choose(self.a).any())
        with self.assertRaises(ValueError):
            ex.boundary(self.a[:0],self.b)
        with self.assertRaises(ValueError):
            model.scores(np.full((1,480),np.nan))

    def test_routing_changes_admission_when_joint_update_would_change_old_answers(self):
        # The base always votes 0. Eighty percent of training supports 0.
        # Distinct features for the other 20% can correct new 1s while reserve
        # counterexamples would be harmed if the same head were used everywhere.
        rng=np.random.default_rng(4632)
        base=unpack(assimilate((rng.normal(size=(480,80)),np.zeros(80),
                               np.zeros((80,10)),np.eye(10)[0]*.1)))
        p=pop.Population(base)
        audio=np.ones((300,480))
        audio[:160]*=-1
        audio[200:280]*=-1
        votes=np.eye(10,dtype='f')[(audio[:,0]>0).astype(int)]
        check=np.ones((50,480))
        check[:,1]=0
        gate=np.zeros(481,dtype='f')
        gate[1]=1
        gate[-1]=-.5
        raw=p.encode()
        self.assertIsNotNone(p._admit(gate,audio,votes,check))
        self.assertIsNone(p._admit(gate,audio,votes,audio[160:200]))
        self.assertEqual(p.encode(),raw)
