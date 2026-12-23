"""Causal boundaries for inquiry, release, transfer, controls and exams."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
try:
    import numpy as np
except ImportError:
    np = None

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
if np is not None:
    from vibeweights.inquiry11ao import Pupil, Policy, Routes, encode, transform, rehearse
    from inquiry11ao import run,verify
    from locate11ao import swap


@unittest.skipIf(np is None,'optional NumPy')
class Inquiry(unittest.TestCase):
    def setUp(self):
        def samples(n):
            rng = np.random.default_rng(n)
            return [(rng.normal(size=(n,512)),np.arange(n)%6) for _ in range(3)]
        self.train,self.monitor,self.feedback = map(samples,(384,24,36))

    def test_budget_and_common_followup(self):
        for challenge in ('none','omit','question','generator'):
            obj = Pupil(123,self.train)
            saved = Routes.update
            calls = []
            def record(net,c,x,y):
                calls.append((c,x.copy(),y.copy()))
                saved(net,c,x,y)
            choice = ((0,1,1,0,challenge),np.zeros(16),np.zeros(4))
            with patch.object(obj.policy,'choose',return_value=choice),patch.object(Routes,'update',record):
                event = obj.step(self.monitor,self.feedback,12)
            self.assertEqual(len(calls),event['steps']+event['paid'])
            self.assertEqual(len(calls)+len(event['q']),12)
            if challenge!='none':
                for i in (-1,-2):
                    for left,right in zip(calls[i],calls[i-2]):
                        np.testing.assert_array_equal(left,right)
                self.assertIsNotNone(event['delayed'])

    def test_no_future_observations(self):
        changed = [(x.copy(),y.copy()) for x,y in self.train]
        for x,y in changed:
            x[144:] = 99999
            y[144:] = (y[144:]+1)%6
        a,b = Pupil(99,self.train),Pupil(99,changed)
        for t in range(4):
            p = a.step(self.monitor,self.feedback,24)
            q = b.step(self.monitor,self.feedback,24)
            self.assertEqual(p,q)
            self.assertTrue(all(i<144 for i in p['q']))
        self.assertEqual(a.save(),b.save())

    def test_feedback_is_after_choice(self):
        a,b = Pupil(123,self.train),Pupil(123,self.train)
        changed = [(x,(y+1)%6) for x,y in self.feedback]
        l,r = a.step(self.monitor,self.feedback,24),b.step(self.monitor,changed,24)
        for k in ('prediction','c','q','k','f','g'):
            self.assertEqual(l[k],r[k])
        self.assertTrue(a.net.equal(b.net))
        self.assertNotEqual(l['actual'],r['actual'])

    def test_restart_and_withdrawal(self):
        args = (self.train,self.monitor,self.feedback)
        trial = run(16521,'free',*args,n=12)
        proof = verify(16521,*args,trial,n=12)
        self.assertEqual(proof['original'],proof['reloaded'])
        self.assertEqual(proof['withdrawn'],proof['altered'])
        self.assertNotEqual(proof['original'],proof['withdrawn'])

    def test_branches_do_not_carry_pauses(self):
        obj,_,states = run(5,'cycle',self.train,self.monitor,self.feedback,n=6)
        for j in range(3):
            copy = Routes.load(obj.net.save())
            rehearse(copy,obj.known.bank(),[(j+1)%3,(j+2)%3]*12,np.random.default_rng([5,j,517]))
            self.assertTrue(copy.equal(Routes.load(states[7+j])))

    def test_crossed_states_are_independent(self):
        a = Pupil(2,self.train)
        for t in range(4):
            a.step(self.monitor,self.feedback,12)
        body = a.net.p[:,:513].copy()
        method = a.policy.save()
        prior = json.loads(encode(method))
        b = Pupil(8,self.train,prior=prior,body=body)
        c = Pupil(8,self.train,body=body)
        self.assertTrue(b.net.equal(c.net))
        self.assertEqual(b.known.ids,[list(range(96))]*3)
        b.step(self.monitor,self.feedback,12)
        self.assertEqual(method,prior)
        np.testing.assert_array_equal(body,a.net.p[:,:513])
        with self.assertRaises(ValueError):
            Policy(dict(prior,ids=[2]))

    def test_hybrid_head_and_transform(self):
        a,b = Pupil(44,self.train),Pupil(9,self.train)
        hybrids = swap(a.net.save(),b.net.save(),b.net.owner)
        np.testing.assert_array_equal(hybrids['01'].p[:,:513],a.net.p[:,:513])
        np.testing.assert_array_equal(hybrids['01'].p[:,513:],b.net.p[:,513:])
        x,y = self.train[0]
        before = x.copy()
        z = transform(x,y,np.arange(24),a.net,0,a.policy.recipe,np.random.default_rng(42))
        np.testing.assert_array_equal(before,x)
        self.assertTrue((abs(z-x[:24])<=.3500001).all())
        self.assertTrue((z[:,300:]!=x[:24,300:]).any())
