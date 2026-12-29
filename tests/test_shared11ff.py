from dataclasses import replace
from itertools import product
from random import Random
import unittest
from unittest.mock import patch

from scripts import shared11ff as lab
from vibeweights.assess11fa import Case, Head
from vibeweights.initiative11fe import Initiative, Opportunity
from vibeweights.shared11ff import Offer, allocate, shared


C = Case('port', 'calm', 'a', 'b', 1, 2, 'pending', 0, False, 0., 0.)


def fixed(keep,check,teach):
    return Head(tuple((float(x),)+(0.,)*11 for x in (keep,check,teach)),(1,1,1))


def extra(value):
    return Initiative((float(value),)+(0.,)*9)


class SharedTests(unittest.TestCase):
    def test_net_gain_is_relative_to_best_free_action(self):
        own = Opportunity(replace(C,world='other'),2,0)
        # 0.9-0.8 < 0.3. An absolute score comparison buys the wrong check.
        self.assertEqual(shared(fixed(.8,.9,1),extra(.3),(C,),(own,),1),('keep','check'))
        self.assertEqual(shared(fixed(-1,.9,1),extra(.3),(C,),(own,),1),('check','keep'))
        self.assertEqual(shared(fixed(-1,-1,-1),extra(0),(C,),(own,),6),('hold','keep'))
        self.assertEqual(shared(fixed(1,1,1),extra(-1),(C,),(own,),6),('keep','keep'))

    def test_missing_use_and_unavailable_actions(self):
        zero = Opportunity(replace(C,world='other',uses=1),0,0)
        old = fixed(-1,1,.1)
        self.assertEqual(shared(old,extra(.2),(replace(C,same_origin=True),),(zero,),1),
                         ('hold','check'))
        self.assertEqual(shared(old,extra(.2),(replace(C,status='withdrawn'),),(zero,),3),
                         ('keep','check'))
        with self.assertRaises(ValueError):
            shared(old,extra(.3),(C,),(Opportunity(C,2,0),),2)

    def test_exhaustive_and_permuted(self):
        rng = Random(878)
        cost = {'keep':0,'hold':0,'check':1,'teach':2}
        for _ in range(120):
            offers = tuple(Offer(replace(C,world=k),'keep',
                           (('teach',float(rng.randrange(-2,9))),('check',float(rng.randrange(-2,8)))))
                           for k in ('a','b','c','d'))
            budget = rng.randrange(8)
            def score(actions):
                total = sum(dict(o.gains).get(a,0) for o,a in zip(offers,actions,strict=True))
                return total,-sum(cost[a] for a in actions)
            best = max(score(path) for path in product(('keep','check','teach'),repeat=4)
                       if sum(cost[a] for a in path)<=budget)
            actual = allocate(offers,budget)
            self.assertEqual(score(actual),best)
            self.assertEqual(allocate(offers[::-1],budget),actual[::-1])

    def test_bad_offers(self):
        for gains in ((('check',float('nan')),),(('teach',.2),('teach',.3)),(('keep',1.),)):
            with self.assertRaises(ValueError):
                Offer(C,'keep',gains)
        with self.assertRaises(ValueError):
            Offer(replace(C,same_origin=True),'keep',(('check',1.),))
        with self.assertRaises(ValueError):
            allocate((),True)

    def test_masking_removes_signals_not_history(self):
        h = Head(((.1,)+(0.,)*11,(0.,)*6+(1.,)+(0.,)*5,(0.,)*12),(1,1,1))
        marked = replace(C,previous=1)
        self.assertEqual(shared(h,extra(0),(marked,),(),1),('check',))
        self.assertEqual(shared(h,extra(0),(marked,),(),1,masked=True),('keep',))

    def test_fe_and_fa2_parity_and_receipt(self):
        s,g,p = 216,'stable','routine'
        parent,state,_ = lab.fa.history(g,s)
        a,b = fixed(.2,.8,.9),extra(.4)
        with patch.object(lab.fa,'exam',side_effect=AssertionError('early exam')):
            sheet = lab.freeze(s,g,p,parent,state,a,b)
        table = lab.evaluate(s,g,p,parent,sheet)
        frozen = lab.fe.freeze(s,g,p,parent,state,a,b)
        old = lab.fe.score(s,g,p,*frozen)
        for k,r in [('fa2','stop'),('fe','initiative'),('previous','previous')]:
            self.assertEqual(table[k]['model'],old[r]['model'])
            self.assertEqual(table[k]['regular'],[old[r][v] for v in ('right','wrong','open')])
        cases,n,models,stamp = sheet
        with self.assertRaises(ValueError):
            lab.evaluate(s,g,'fault',parent,sheet)
        entry = models['joint']
        models['joint'] = (*entry[:3],(True,)*len(cases),entry[-1])
        with self.assertRaises(ValueError):
            lab.evaluate(s,g,p,parent,(cases,n,models,stamp))
