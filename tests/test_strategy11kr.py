"""Forward-only policy fitting, tie order, real selection and feature parity."""
from unittest import TestCase
from unittest.mock import patch

import numpy as np
from scripts import strategy11kr as study
from vibeweights.strategy11kr import Strategy, features, METHODS


def effects(i, gain=2, harm=0):
    return [[gain,harm] if k==i else [0,0] for k in range(len(METHODS))]


class Choice(TestCase):
    def setUp(self):
        self.x = [2,3,20000,13000,800,40000,2]

    def test_only_closed_schools(self):
        entries = [dict(seed=seed,x=self.x,effects=effects(seed+1,seed*6+1)) for seed in range(3)]
        self.assertEqual(study.fit(entries,0,'past','learned').choose([self.x]),[0])
        self.assertEqual(study.fit(entries,1,'past','learned').choose([self.x]),[1])
        self.assertEqual(study.fit(entries,1,'loo','learned').choose([self.x]),[3])
        entries[1]['effects'] = None
        self.assertEqual(study.fit(entries,1,'loo','learned').choose([self.x]),[3])
        entries[2]['x'] = None
        self.assertEqual(study.fit(entries,1,'past','learned').choose([self.x]),[1])
        with self.assertRaises(ValueError):
            study.fit(entries,1,'current','learned')

    def test_extra_errors_and_ties(self):
        values = effects(3,3,1)
        values[4] = [3,1]
        policy = Strategy.fit([self.x],[values])
        self.assertEqual(policy.choose([self.x]),[3])
        self.assertEqual(policy.choose([self.x],3),[0])
        self.assertEqual(policy.choose([self.x],4),[0])
        values[3][0] = 0
        self.assertEqual(policy.choose([self.x]),[3])

    def test_counterfactual_context(self):
        early, late = self.x, self.x[:]
        late[1] = 7
        outcomes = [effects(3),effects(5)]
        inputs = [early,late]
        self.assertEqual(Strategy.fit(inputs,outcomes).choose(inputs),[3,5])
        for method in ('blind','age'):
            self.assertEqual(Strategy.fit(inputs,outcomes,method).choose(inputs),[3,3])
        late[0] = 24
        self.assertEqual(Strategy.fit(inputs,outcomes,'age').choose(inputs),[3,5])

    def test_positive_and_negative_counts(self):
        for bad in (True,0.2,-1,17):
            with self.assertRaises(ValueError):
                Strategy.fit([self.x],[effects(1,bad)])
        for wrong in (effects(0),effects(1,10,7),effects(1)[:-1]):
            with self.assertRaises(ValueError):
                Strategy.fit([self.x],[wrong])
        with self.assertRaises(ValueError):
            Strategy.fit([self.x],[])
        for bad in (True,0,1.0):
            with self.assertRaises(ValueError):
                Strategy.fit([],[]).choose([self.x],bad)

    def test_geometry_does_not_depend_on_donor_order(self):
        eye = np.eye(3,dtype=np.int64)*10
        idx = np.array([0,1,2])
        for order in (idx,idx[::-1]):
            out = features(eye,eye[order],6,order)
            self.assertEqual(out,[6,3,300,100,300,300,3])
            self.assertEqual(Strategy.fit([out],[effects(1)],classes=3).choose([out]),[1])
        self.assertEqual(features(eye,eye[[0,0,2]],6,np.array([-1,-1,2]))[1],1)
        with self.assertRaises(ValueError):
            features(eye,eye,6,np.array([0,0,1]))

    def test_select_one_without_alternatives_or_feedback(self):
        x = np.arange(1,49).reshape(3,2,8)
        state = study.kl.jy.Local.fit(x)
        bank = state.own[:,::-1].copy()
        with patch.object(study.kl.kd,'decide',side_effect=AssertionError), patch.object(
                study,'learn',side_effect=AssertionError):
            for method in ('own','quarter','half','mutual','full'):
                self.assertEqual(study.compile_one(method,x,state,bank,None).shape,(3,8))
            for method in METHODS:
                own = study.compile_one(method,x,state,None,None)
                np.testing.assert_array_equal(own,state.own)
                self.assertFalse(np.shares_memory(own,state.own))
