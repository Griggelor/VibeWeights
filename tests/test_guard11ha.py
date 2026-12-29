"""Independent checks for the HA experiment boundary and its actual payment path."""
from itertools import product
from unittest import TestCase

from scripts import frames11ha as lab
from vibeweights import frames11ha as ha
from vibeweights.fused11gm import Head, pin


class MarketBoundary(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seed = 28999
        cls.data = lab.gp.materials(cls.seed)
        cls.market = lab.gp.market(cls.seed,'aligned',cls.data)[0]

    def test_equal_price_swap_must_not_relabel_foreign_activity(self):
        left,right = [('A',w) for w in lab.WORDS[:2]]
        bad = dict(self.market)
        bad[left],bad[right] = bad[right],bad[left]
        with self.assertRaises(ValueError):
            lab.survey(self.seed,'aligned',bad)

    def test_no_truncation_to_first_word(self):
        bad = dict(self.market)
        key = ('A',lab.WORDS[0])
        bad[key] = Head.build({key[1]:(1,)*9,'zzz':(-1,)*9}).pack()
        with self.assertRaises(ValueError):
            lab.survey(self.seed,'aligned',bad)

    def test_mode_must_be_named_even_for_empty_table(self):
        for packets in ({},self.market):
            with self.assertRaises(ValueError):
                lab.survey(self.seed,'aligned',packets,'typo')

    def test_reverse_input_unchanged_delivery_and_cost(self):
        survey = lab.survey(self.seed,'aligned',self.market)
        reverse = lab.survey(self.seed,'aligned',dict(reversed(self.market.items())))
        self.assertEqual(reverse,survey)
        states,_,costs,_ = lab.study(self.seed,self.data,'ha',28,reverse)
        self.assertEqual(costs[:3],[12,8,8])
        for state in states:
            delivered = {(s,w):v for s,w,_,_,v in state.deliveries}
            self.assertEqual(delivered,{k:Head.restore(v,pin(v)).weights[0][1]
                                       for k,v in self.market.items()})

    def test_exam_vectors_never_selected_for_any_own_lesson(self):
        for stage,world in (('ha','aligned'),('hm','overlap'),('hq','switch')):
            previous = {}
            data = self.data
            if stage=='hq':
                data,packets,previous,*_ = lab.prelude(self.seed,self.data)
            elif stage=='hm':
                packets = lab.evolve(self.seed,data,world)[1]
            else:
                packets = self.market
            exam = set(data[-1])
            paid = lab.survey(self.seed,world,packets,t=int(stage=='hq'))
            for arm in ('local','target','selected'):
                _,records,costs,_ = lab.study(self.seed,data,stage,lab.BUDGET[stage],
                    paid if arm=='selected' else ({},[]),previous.get(arm),arm=='target')
                self.assertEqual(sum(costs[:3]),lab.BUDGET[stage])
                self.assertTrue(exam.isdisjoint((w,x) for w,x,y in records[-1]))
                self.assertEqual(len(set(records[-1])),len(records[-1]))


class SensorBoundary(TestCase):
    def test_every_single_bad_read_with_only_one_live_channel(self):
        for n in (1,2,4,5,8,16,17):
            for axis,sign in product(range(n),(-1,1)):
                for defect in range(2+2*((n-1).bit_length()//2)):
                    calls = []
                    def echo(question):
                        value = sign*question[axis]
                        calls.append(question)
                        return (0,)*(n-1)+(-value if len(calls)-1==defect else value,)
                    result = ha.measure(n,echo,'adaptive')
                    self.assertEqual(result.axes,(0,)*(n-1)+(sign*(axis+1),))
                    self.assertGreater(len(calls),defect+1)
