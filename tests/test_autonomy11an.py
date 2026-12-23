"""Paired causal checks without the research archives."""
import json
from pathlib import Path
import sys
import unittest
try:
    import numpy as np
except ImportError:
    np = None

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
if np is not None:
    from vibeweights.autonomy11an import Experience, Evidence, Method, exercise, encode
    from autonomy11an import train_line, revision


@unittest.skipIf(np is None,'optional NumPy')
class Lifetime(unittest.TestCase):
    def setUp(self):
        def data(n):
            rng = np.random.default_rng(n)
            return [(rng.normal(size=(n,512)),np.arange(n)%6) for _ in range(3)]
        self.train,self.monitor,self.feedback = map(data,(156,24,36))
        self.w = np.random.default_rng(42).normal(size=72).tolist()

    def pupil(self,kind='live',prior=None):
        return Experience(300,self.train,self.w,kind,prior)

    def test_purchases_are_atomic(self):
        bank = Evidence(self.train)
        bank.confirm(0,[96,99,97,103])
        for bad in ([96,110,111,112],[110,110,112,113],[1],[110,111,112,918]):
            with self.assertRaises(ValueError):
                bank.confirm(0,bad)
        self.assertEqual(len(bank.bank()[0][0]),100)
        self.assertEqual(len(bank.unseen[0]),56)

    def test_unseen_answers_do_not_affect_questions(self):
        changed = [(x.copy(),y.copy()) for x,y in self.train]
        for x,y in changed:
            y[96:] = (y[96:]+1)%6
        a,b = self.pupil(),Experience(300,changed,self.w,'live')
        for t in range(15):
            left = a.step(self.monitor,self.feedback)
            right = b.step(self.monitor,self.feedback)
            self.assertEqual(left['c'],right['c'])
            self.assertEqual(left['ids'],right['ids'])
            if left['ids']:
                self.assertFalse(a.pupil.equal(b.pupil))
                break
        else:
            self.fail('missing question')

    def test_no_feedback_before_decision(self):
        a,b = self.pupil(),self.pupil()
        changed = [(x,(y+1)%6) for x,y in self.feedback]
        l,r = a.step(self.monitor,self.feedback),b.step(self.monitor,changed)
        for k in ('c','ids','program','predicted','expected','monitor'):
            self.assertEqual(l[k],r[k])
        self.assertTrue(a.pupil.equal(b.pupil))
        self.assertNotEqual(l['later'],r['later'])

    def test_identical_questions_and_pricing(self):
        kwargs = dict(train=self.train,monitor=self.monitor,feedback=self.feedback,weights=self.w,n=12)
        a,log,_ = train_line(300,'live',**kwargs)
        forced = [(r['c'],r['ids']) for r in log]
        b,paired,_ = train_line(300,'matched',forced=forced,**kwargs)
        self.assertEqual(forced,[(r['c'],r['ids']) for r in paired])
        self.assertEqual(a.known.ids,b.known.ids)
        self.assertTrue(all(r['steps']+len(r['ids'])==8 for r in log+paired))
        self.assertNotEqual(a.pupil.save(),b.pupil.save())

    def test_pauses_are_independent(self):
        from vibeweights.autonomy11an import Routes, rehearse
        obj,_,states = train_line(300,'live',self.train,self.monitor,self.feedback,self.w,12)
        for c in range(3):
            fresh = Routes.load(obj.pupil.save())
            rehearse(fresh,obj.known.bank(),[(c+1)%3,(c+2)%3]*12,
                     np.random.default_rng([300,c,517]))
            self.assertTrue(fresh.equal(Routes.load(states[7+c])))

    def test_restart_and_withdrawal(self):
        data = (self.train,self.monitor,self.feedback)
        main = train_line(300,'live',*data,self.w,12)
        checks = revision(300,data,self.w,12,main)
        self.assertEqual(checks['original'],checks['reloaded'])
        self.assertEqual(checks['withdrawn'],checks['altered'])
        self.assertNotEqual(checks['original'],checks['withdrawn'])

    def test_portable_method_does_not_restore_state(self):
        source = self.pupil()
        for _ in range(5):
            source.step(self.monitor,self.feedback)
        record = encode(source.method.save())
        fresh = self.pupil(prior=json.loads(record))
        self.assertTrue(fresh.pupil.equal(self.pupil().pupil))
        self.assertEqual(fresh.known.ids,[list(range(96))]*3)
        fresh.step(self.monitor,self.feedback)
        self.assertEqual(encode(source.method.save()),record)
        with self.assertRaises(ValueError):
            Method(dict(json.loads(record),ids=[50]))

    def test_generated_inputs_never_overwrite_facts(self):
        active = self.pupil()
        pair = active.known.bank()[0]
        before = tuple(a.copy() for a in pair)
        code = [['contrast',1.5],['fresh',1],['pair',-.2],['centroid',1]]
        exercise(active.pupil,0,pair,self.w,code,np.random.default_rng(42),5)
        for x,y in zip(pair,before):
            np.testing.assert_array_equal(x,y)
        self.assertEqual(active.known.ids[0],list(range(96)))
