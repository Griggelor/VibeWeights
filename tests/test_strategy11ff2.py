from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from scripts import strategy11ff2 as lab
from vibeweights.assess11fa import Case, Head
from vibeweights.initiative11fe import Initiative, Opportunity
from vibeweights.strategy11ff2 import Strategy, describe

C = Case('port','calm','alpha','beta',1,3,'pending',-1,False,0.,0.)


class StrategyTests(TestCase):
    def test_solved_intercept_and_price(self):
        x = (1.,)+(0.,)*14
        s = Strategy.fit([(x,(5,1))])
        self.assertEqual(s.right,(2.5,)+(0.,)*14)
        self.assertEqual(s.wrong,(.5,)+(0.,)*14)
        self.assertEqual(s.choose(x,4),'joint')
        self.assertEqual(s.choose(x,8),'split')
        self.assertEqual(s.choose(x,5),'split')
        for bad in (True,-1,float('nan')):
            with self.assertRaises(ValueError):
                s.choose(x,bad)

    def test_exclude_labels_from_features(self):
        def features(case,name):
            o = Opportunity(replace(case,world=name,uses=2),2,1)
            return describe((case,),(o,),('check','keep'),('hold','check'))
        a = features(C,'school')
        b = features(replace(C,world='garden',cue='changed',owner='x',other='y'),'hospital')
        self.assertEqual(a,b)
        self.assertEqual(a[-6:],(0,-1,0,-1,-2,3))
        self.assertEqual(len(a),15)

    def test_incomplete_or_impossible_decisions(self):
        for actions in ((), ('check','teach'), ('unknown',), ('hold',)):
            with self.assertRaises(ValueError):
                describe((replace(C,status='withdrawn'),),(),actions,('keep',))
        with self.assertRaises(ValueError):
            describe((C,),(Opportunity(C,3,1),),('keep','keep'),('keep','keep'))
        with self.assertRaises(ValueError):
            Strategy.fit([])

    def test_equal_cost_can_hide_an_exchanged_question(self):
        actions = [('check','keep'), ('keep','check')]
        expected = lab.pin(lab.encode(actions))
        lab.check_inputs(actions,expected)
        with self.assertRaises(ValueError):
            lab.check_inputs(actions[::-1],expected)

    def test_subset_cost_and_earliest_decision(self):
        old = Head(((0.,)*12,)*3,(1,1,1))
        own = Initiative((1.,)+(0.,)*9)
        s,g,p = 216,'stable','routine'
        parent,state,_ = lab.fa.history(g,s)
        order = []
        def select(a,b,cases,options,seed):
            plans,features = lab.prepare(a,b,cases,options,seed)
            order.append('selected')
            self.assertEqual(len(features),15)
            return plans
        def ask(*args):
            order.append('request')
            return None
        with patch.object(lab.fa,'request',side_effect=ask), \
                patch.object(lab.fa,'exam',side_effect=AssertionError('early exam')):
            sheet = lab.ff.freeze(s,g,p,parent,state,old,own,planner=select,names=lab.ARMS)
        self.assertEqual(order[0],'selected')
        scores = lab.ff.evaluate(s,g,p,parent,sheet,names=lab.ARMS)
        self.assertEqual(scores['split']['paid'],2)
        self.assertEqual(scores['matched']['paid'],2)
        self.assertEqual(scores['joint']['paid'],6)
        self.assertEqual(len(order)-1,sum(item['paid'] for item in scores.values()))
        self.assertTrue(set(lab.SEEDS).isdisjoint(lab.ff.SEEDS))
