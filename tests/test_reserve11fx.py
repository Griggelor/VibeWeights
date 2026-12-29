"""Known traffic laws and boundaries for the FX transfer."""
from dataclasses import replace
from unittest import TestCase

from scripts import reserve11fx as fx
from vibeweights.assess11fa import Case, pin
from vibeweights.reserve11fx import Forecast
from vibeweights.shared11ff import Offer

BASE = Case('port','calm','alpha','beta',1,3,'pending',-1,False,0.,0.)
OFFERS = tuple(Offer(replace(BASE,cue='q'+str(i)),'keep',(('check',1.),)) for i in range(2))


class Reserve(TestCase):
    def test_wait_for_one_use_only_if_it_repays_the_delay(self):
        # If equally likely futures demand opposite checks, buying early
        # yields 50. Waiting yields either 98 or 20 in the two experiments.
        for n,expected in [(49,1),(10,0),(25,0)]:
            model = Forecast((50,50),((n,0),(0,n))).bind((80,20))
            actions,left = model.plans(OFFERS,(0,1),1)['learned']
            self.assertEqual(left,expected)
            self.assertEqual(actions.count('check'),1-left)
            self.assertEqual(model.later((.8,.2)),(1.,0.))
            self.assertEqual(model.later((0.,1.)),(0.,1.))

    def test_displacement_groups_use_totals_not_means_of_unequal_periods(self):
        model = Forecast.learn([((80,20), ((8,2),(4,1),(0,1))),
                                ((2,8), ((2,8),(3,7),(0,2)))],1,2)
        self.assertEqual(model,Forecast((29,9),((13,5),(0,0))))
        self.assertEqual(model.bind((1,2)).total,(9,29))
        self.assertEqual(model.bind((1,2)).later((1.,0.)),(1.,0.))

    def test_first_purchase_is_indivisible(self):
        offer = Offer(BASE,'hold',(('teach',1.),))
        plans = Forecast((24,12),((15,6),)).bind((2,1)).plans((offer,),(0,),2)
        self.assertEqual(set(plans.values()),{(('teach',),0)})

    def test_alphabet_is_not_fixed_to_eight_slots(self):
        for size in (1,3,11):
            a = (2,)*size
            data = [(a,(a,a,a))]
            model = Forecast.learn(data,1,1)
            self.assertEqual(model.total,(6,)*size)
            self.assertEqual(model.tails,((4,)*size,))
            self.assertEqual(model.bind(a).later((1/size,)*size),(1/size,)*size)

    def test_head_round_trip_and_foreign_update(self):
        raw = fx.FILE.read_bytes()
        model = Forecast.unpack(raw,fx.DIGEST)
        self.assertEqual(model.pack(),raw)
        self.assertEqual(sum(model.total),512*640)
        with self.assertRaises(ValueError):
            Forecast.unpack(raw,pin(raw+b' '))
        with self.assertRaises(ValueError):
            Forecast.unpack(raw+b' ',pin(raw+b' '))
        for row in [((1,),((2,),)), ((1,),((False,),)), ((0,),((0,),)), ((2,),((1,1),))]:
            with self.assertRaises(ValueError):
                Forecast(*row)
        for data in [[], [((1,),((1,),))], [((1,),((1,),(1,))), ((1,1),((1,1),(1,1)))]]:
            with self.assertRaises(ValueError):
                Forecast.learn(data,1,4)

    def test_course_usage_matches_real_history(self):
        history,blocks = next(fx.closed())
        parent,state,_ = fx.fr.fa.history('stable',496)
        self.assertEqual(history,fx.fr.prior(state))
        self.assertEqual([sum(row) for row in blocks],[32]*20)
        forecast = Forecast.unpack(fx.FILE.read_bytes(),fx.DIGEST)
        before = parent.pack()
        _,traffic = fx.fr.stream(496,0,'temporary')
        trace,prices = [],[]
        result,*_ = fx.fr.episode(fx.fr.fit.load(),496,'stable','routine',parent,state,traffic,
                                   forecast=forecast,trace=trace,reservations=prices)
        self.assertEqual(set(result),set(fx.fr.EXPANDED))
        self.assertEqual({row[7] for row in result.values()},{6})
        self.assertEqual([result[k][11] for k in ('learned','half')],prices[0][1:])
        self.assertEqual(parent.pack(),before)
