from dataclasses import replace
from itertools import product
from random import Random
from unittest import TestCase
from unittest.mock import patch

from scripts import value11gq as lab
from vibeweights import value11gq as gq
from vibeweights.assess11fa import Case
from vibeweights.shared11ff import Offer
from vibeweights.horizon11gg import Job, schedule


def job():
    offers = tuple(Offer(Case('test',w,'one','two',3,5,'pending',1,False,0.,0.),
                         'keep',(('check',1.25),('teach',2.))) for w in ('a','b','c'))
    return Job(offers,(0,1,2),(.6,.3,.1),(1.,1.,-2.),12.,6.,(.5,.25))


class Offers(TestCase):
    def test_optional_prices_exact_optimum_and_ties(self):
        bids = (((2,6),(1,4)),((2,7),(1,2)),((3,7),(1,-2)),(),((2,0),))
        for cap in range(12):
            def worth(indices):
                cost = income = 0
                for pos,i in enumerate(indices):
                    if i!=-1:
                        a,b = bids[pos][i]
                        cost += a
                        income += b
                return (income,-cost) if cost<=cap else (-10**4,0)
            paths = product(*(range(-1,len(offers)) for offers in bids))
            self.assertEqual(worth(gq.allocate(bids,cap)),max(map(worth,paths)))
        self.assertEqual(gq.allocate((((3,5),(2,5)),),3),(1,))
        self.assertEqual(gq.allocate(((),((1,-1),(2,0))),8),(-1,-1))

    def test_malformed_bids(self):
        for cap in (True,1.0,-1):
            with self.assertRaises(ValueError):
                gq.allocate((),cap)
        for group in [((0,5),),((1,True),),((1,2.0),),((2,),),[(1,3)]]:
            with self.assertRaises(ValueError):
                gq.allocate((group,),2)

    def test_inverse_probability_corrects_repeated_offers(self):
        q = gq.Quote('check',(0,)*12,2*gq.UNIT,0)
        t = replace(q,action='teach',baseline=-gq.UNIT)
        # Three routes propose a payment, two of them buy the same check.
        item = gq.Item(0,0,('check','teach','check','keep'),gq.UNIT,(q,t))
        observations = [list(item.residuals(j,reward)) for j,reward in enumerate((5,-3,5,2))]
        for i,expected in enumerate((3,-5)):
            self.assertEqual(sum(r[i][1] for r in observations)//4+(q,t)[i].baseline,expected*gq.UNIT)
        for i,y in [(4,2),(-1,1),(True,1),(1,False)]:
            with self.assertRaises(ValueError):
                list(item.residuals(i,y))

    def test_fixed_purchase_immutable_even_if_demand_reverses(self):
        before = (job(),)
        after = (replace(job(),shares=(.01,.01,.98)),)
        first,last = schedule(before,1,2)
        menu = gq.Menu.propose(before,after,first,last,2)
        for weights in [(0,)*12,(10**6,)*12,(-10**6,)*12]:
            chosen = menu.choose(weights)
            lab.validate(before[0].offers,first[0],chosen[0],2)
        self.assertEqual(menu.plans[3],first)
        with self.assertRaises(ValueError):
            menu.settle(0,first,(0,)*len(menu.items))
        with self.assertRaises(ValueError):
            menu.settle(0,last,())
        for change in (dict(risk=(0.,1.)),dict(later=1.),dict(free_values=(0.,0.,0.))):
            with self.assertRaises(ValueError):
                gq.Menu.propose(before,(replace(after[0],**change),),first,last,2)

    def test_no_demand_no_afterthought(self):
        old = (replace(job(),later=0.),)
        first,last = schedule(old,1,2)
        menu = gq.Menu.propose(old,old,first,last,2)
        self.assertEqual(menu.choose((0,)*12),first)

    def test_disjoint_instruction_and_application(self):
        for a,b in [([880],[880]),([927,927],[928]),([880],[True])]:
            with self.assertRaises(ValueError):
                lab.run(a,b)
        with self.assertRaises(ValueError):
            gq.fit((((False,)*12,1),))

    def test_only_one_executed_route_in_training(self):
        gg = lab.gg
        models = lab.fr.fit.load(),gg.gc.load()[0],gg.gc.fy.load()[0]
        item = next(gg.gc.cases([450]))
        calls = []
        def scene():
            return lab.Session(*models[:2],item,gg.gc.traffic(450,item[1],item[-2]))
        w = scene()
        original = w.contact
        def ask(c,a):
            calls.append(c.key)
            return original(c,a)
        w.contact = ask
        with self.assertRaises(ValueError):
            w.reward(0)
        result = lab.experiment((w,),models[2],rng=Random(1))
        self.assertEqual(len(w.orders),1)
        self.assertEqual(len(calls),len(set(calls)))
        self.assertEqual(gg.fee(w.orders[0][1]),result[3][7])
        self.assertTrue(result[-1])
        with patch.object(lab.Session,'reward',side_effect=AssertionError('feedback in test')):
            row = lab.experiment((scene(),),models[2],gq.fit(result[-1]))
        self.assertEqual(len(row[-1]),len(lab.ARMS))
        self.assertTrue(all(sum(r[:3])==640 for r in row[-1]))
