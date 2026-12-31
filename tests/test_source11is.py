"""Contract, perturbation and out-of-process tests for the IS receiver."""
import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import permutations

import source11is as trial
from vibeweights import source11is as s


class Receipts(unittest.TestCase):
    initial = (((1,1,1),1),((-1,-1,1),-1))
    sources = (('z',(7,0,1)),('a',(-3,4,0)))
    question = (1,-1,-1)

    def start(self):
        return s.Receiver('x',self.initial,self.sources)

    def test_vote_precedes_the_outcome(self):
        r = self.start()
        t = r.issue(self.question)
        self.assertEqual(t.votes,(1,0))
        self.assertEqual(t.omitted,(0,1))
        with self.assertRaises(ValueError):
            r.issue((1,1,-1))
        with self.assertRaises(ValueError):
            r.evidence()
        with self.assertRaises(ValueError):
            r.without('a')
        for stale in (replace(t),self.start().issue(self.question),None):
            with self.assertRaises(ValueError):
                r.settle(stale,True)
        with self.assertRaises(ValueError):
            r.settle(t,1)
        r.settle(t,True)
        with self.assertRaises(ValueError):
            r.settle(t,True)
        with self.assertRaises(ValueError):
            r.issue(self.question)

    def test_missing_is_unscored(self):
        r = self.start()
        empty = r.evidence()
        t = r.issue(self.question)
        r.settle(t,None)
        self.assertEqual(r.evidence().features,empty.features)
        self.assertEqual(r.evidence().events,((self.question,None),))
        self.assertEqual(r.without('a').evidence().events,r.evidence().events)
        # Only the missing-fraction column is allowed to change.
        for before,after in zip(empty.design((600,200)),r.evidence().design((600,200)),strict=True):
            for i,(left,right) in enumerate(zip(before,after,strict=True)):
                self.assertEqual(right,before[i-2] if i%s.CONTEXT==2 else left)
        self.assertEqual(r.evidence().bank((600,200)),empty.bank((600,200)))

    def test_invalid_inputs(self):
        for sources in (self.sources*2,[self.sources[0]],(('a',(0,0,0)),),
                        (('b',(1,True,1)),),((' a',(1,0,1)),),(('a',(1,1)),)):
            with self.assertRaises(ValueError):
                s.Receiver('x',self.initial,sources)
        for initial in ((),self.initial*2,((self.question,True),),(((0,0,0),1),)):
            with self.assertRaises(ValueError):
                s.Receiver('x',initial,self.sources)
        r = self.start()
        for x in ((0,0,0),self.initial[0][0],(1,2),('a',0,1)):
            with self.assertRaises(ValueError):
                r.issue(x)
        for c in ((10,),(-1,500),(1,1001),(),(False,50)):
            with self.assertRaises(ValueError):
                r.evidence().prior(c)

    def test_identical_values_are_distinct_sources(self):
        same = self.sources[0][1]
        r = s.Receiver('x',self.initial,(('z',same),('a',same)))
        self.assertEqual(r.without('a').evidence().sources,(('z',same),))
        with self.assertRaises(ValueError):
            r.without('a').without('a')

    def test_concurrent_settlement_consumes_once(self):
        r = self.start()
        t = r.issue(self.question)
        def attempt(_):
            try:
                r.settle(t,False)
            except ValueError:
                return 0
            return 1
        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(pool.map(attempt,range(16))),1)
        self.assertEqual(len(r.evidence().events),1)

    def test_order_and_renaming(self):
        offers = self.sources+(('third',(2,1,-1)),)
        model = s.Model((11,)*s.CAL,tuple(range(1,s.SIZE+1)))
        def value(p):
            student,_ = trial.receive('x',self.initial,p,((self.question,1),))
            return student.evidence().compile(model)
        for order in permutations(offers):
            self.assertEqual(value(order),value(offers))
            self.assertEqual(value(tuple((str(i),row) for i,(_,row) in enumerate(order))),value(offers))

    def test_different_actions_same_retained_feedback(self):
        labels = ((self.question,1),((1,1,-1),0),((-1,1,1),None))
        original,log = trial.receive('x',self.initial,self.sources,labels)
        cut = original.without('a')
        clean,other = trial.receive('x',self.initial,self.sources[:1],labels)
        self.assertTrue(any((x^y)&1 for x,y in zip(log,other,strict=True)))
        self.assertEqual(cut.evidence(),clean.evidence())
        self.assertEqual(cut.without('z').evidence(),original.without('z').without('a').evidence())
        self.assertEqual(len(original.evidence().sources),2)

    def test_exclusion_and_reentry(self):
        state = self.start().evidence()
        self.assertEqual(state.credits((-s.UNIT,)*1+(0,)*(s.CAL-1)),(0,0))
        self.assertEqual(state.credits((11*s.UNIT,)+(0,)*(s.CAL-1)),(1000,1000))
        self.assertEqual(state.prior((0,0)),self.start().without('a').without('z').evidence().prior(()))
        self.assertNotEqual(state.prior((0,1000)),state.prior((500,1000)))

    def test_bad_fits(self):
        for samples in ((),(((1,)*s.CAL,True),),(((0,)*s.CAL,2001),),(((1,2),1),)):
            with self.assertRaises(ValueError):
                s.fit(samples,s.CAL)
        with self.assertRaises(ValueError):
            s.Model((1,)*s.CAL,(1,)*3)


class Cohorts(unittest.TestCase):
    def test_paired_examples_and_unchanged_activities(self):
        for cell in trial.CELLS:
            for seed in range(25000,25008):
                changed = 0
                for w in trial.W:
                    plain,bad = (trial.make(seed,w,*cell,flag) for flag in (False,True))
                    self.assertEqual((plain[0],plain[2:5],plain[6:]),(bad[0],bad[2:5],bad[6:]))
                    changed += plain[1]!=bad[1]
                    if bad[5]==-1:
                        self.assertEqual(plain,bad)
                    inputs = [x for x,_ in plain[0]+plain[2]]+sum(map(list,plain[7:]),[])
                    self.assertEqual(len(set(inputs)),len(inputs))
                self.assertEqual(changed,2)

    def test_splits_reject_overlap_and_repeat(self):
        for a,b,c in (((1,),(1,),(2,)),((1,2),(4,),(1,)),((1,),(2,),(2,)),
                      ((1,),(2,),(3,3)),((),(2,),(3,)),((True,),(2,),(3,))):
            with self.assertRaises(ValueError):
                trial.run(a,b,c,trial.CELLS[:1])
        for cells in ((),trial.CELLS*2,((9,'flat',0),)):
            with self.assertRaises(ValueError):
                trial.run((1,),(2,),(3,),cells)

    def test_export_after_adaptation(self):
        record = trial.run(range(25000,25002),range(25002,25004),range(25004,25005),trial.CELLS[:1])
        a,b = (g[2][0] for g in record['groups'])
        self.assertEqual(a[3][-1],b[3][-1])
        self.assertNotEqual(a[3],b[3])
        self.assertEqual(record['published'],0)
