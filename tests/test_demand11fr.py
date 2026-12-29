"""Small independent oracles for the FR learning and scheduling boundaries."""
from dataclasses import replace
from itertools import product
from math import isclose
from unittest import TestCase

from scripts import demand11fr as d
from vibeweights.assess11fa import Case, PRICE, pin
from vibeweights.demand11fr import Demand, Factors, Rates, finish, initial, ordered
from vibeweights.shared11ff import Offer


C = Case('port','calm','alpha','beta',1,3,'pending',-1,False,0.,0.)


class Learning(TestCase):
    def test_silence_only_changes_availability(self):
        observed = [((1.,), y) for y in (1,1,1,1,1,-4)]
        missing = [((1.,),0)]*6
        full = Rates.fit(observed)
        half = Rates.fit(observed+missing)
        self.assertEqual(full.correct,half.correct)
        self.assertEqual(half.available,(.5,))
        self.assertAlmostEqual(half.value((1.,)),1/12)
        with self.assertRaises(ValueError):
            Rates.fit(missing)
        for value in (True,2,-1):
            with self.assertRaises(ValueError):
                Rates.fit(observed+[((1.,),value)])

    def test_pinned_head_has_no_teaching_examples(self):
        _,_,_,f = d.fit.load()
        raw = f.pack()
        self.assertEqual(f, Factors.unpack(raw,pin(raw)))
        self.assertNotIn(b'campus',raw)
        with self.assertRaises(ValueError):
            Factors.unpack(raw+b' ',pin(raw+b' '))
        with self.assertRaises(ValueError):
            Factors.unpack(raw,pin(b''))
        with self.assertRaises(ValueError):
            replace(f,reviews=f.reviews[:-1])

    def test_monitor_uses_joint_channel_not_only_world(self):
        prior = (90,10,90,10,90,10)
        state = Demand(prior)
        self.assertFalse(state.observe(0,(9,1,9,1,9,1)))
        self.assertTrue(state.observe(1,(1,19,1,19,1,19)))
        self.assertGreater(state.estimate()[1],state.estimate()[0])
        self.assertLess(state.estimate(count=True)[1],state.estimate(count=True)[0])
        self.assertAlmostEqual(sum(state.estimate()),1.)

    def test_epochs_and_invalid_counts_are_atomic(self):
        state = Demand((0,0))
        for t,row in [(True,(1,2)),(1,(0,1)),(0,(-1,1)),(0,(False,0)),(0,(1,)),
                      (0,(2**31,2)),(0,[0,1])]:
            with self.assertRaises(ValueError):
                state.observe(t,row)
            self.assertEqual((state.clock,state.estimate()),(0,(.5,.5)))
        state.observe(0,(0,0))
        with self.assertRaises(ValueError):
            state.observe(0,(1,0))
        self.assertEqual(state.clock,1)

    def test_grouped_budget_matches_exhaustive_search(self):
        offers = tuple(Offer(replace(C,cue='q'+str(i)),'keep',g) for i,g in enumerate((
            (('check',1.),('teach',2.2)),(('check',1.25),('teach',.5)),
            (('check',.5),('teach',2.)),(('check',-2.),))))
        topics = (0,1,0,1)
        for shares in ((.1,.9),(.25,.75),(.9,.1)):
            for budget in range(8):
                selected = ordered(offers,topics,shares,budget)
                self.assertEqual(len(selected),len(dict(selected)))
                self.assertEqual(sum(PRICE[a] for _,a in selected),budget)
                gain = sum(dict(offers[i].gains)[a]*shares[topics[i]] for i,a in selected)
                feasible = (sum(g*shares[t] for (_,g),t in zip(row,topics)) for row in
                            product(*[(('keep',0.),)+o.gains for o in offers])
                            if sum(PRICE[a] for a,_ in row)==budget)
                self.assertTrue(isclose(gain,max(feasible),abs_tol=1e-10))
                first,left = initial(offers,topics,shares,budget)
                final = finish(offers,topics,shares[::-1],first,left)
                self.assertEqual(sum(PRICE[a] for a in final),budget)
                self.assertTrue(all(not PRICE[a] or a==b for a,b in zip(first,final)))
        for args in ((offers,topics,(.2,.3),2), (offers,topics,(.5,.5),8),
                     (offers*2,topics*2,(.5,.5),2),(offers,topics,(.5,.5),True)):
            with self.assertRaises(ValueError):
                ordered(*args)

    def test_replanning_changes_only_unpaid_questions(self):
        offers = tuple(Offer(replace(C,cue='q'+str(i)),'keep',(('check',1.),)) for i in range(4))
        topics = (0,0,1,1)
        first,left = initial(offers,topics,(.9,.1),2)
        self.assertEqual(first,('check','keep','keep','keep'))
        self.assertEqual(finish(offers,topics,(.1,.9),first,left),('check','keep','check','keep'))
        self.assertEqual(finish(offers,topics,(.9,.1),first,left),('check','check','keep','keep'))

    def test_contact_interruption_makes_working_copy_unusable(self):
        parent, state, _ = d.fa.history('stable',448)
        case = d.fk.inputs(448,'routine',parent,state)[1][0].case
        original = parent.pack()
        calls = []
        def stop(*args):
            calls.append(args)
            raise TimeoutError
        b = d.Branch(parent,(case,),1,stop)
        with self.assertRaises(TimeoutError):
            b.buy(('check',))
        with self.assertRaises(ValueError):
            b.buy(('check',))
        self.assertEqual(len(calls),1)
        self.assertEqual(parent.pack(),original)
