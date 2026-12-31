from dataclasses import replace
from unittest import TestCase

from scripts import compose11io as lab
from vibeweights import compose11io as io


class Composition(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.beta = lab.ht.lab.coefficients()
        cls.fit = io.fit(tuple(lab.teach(24927,cls.beta)))

    def test_integer_design_and_target(self):
        learner = io.Learner('a',(1,0))
        c = io.columns(learner)
        self.assertEqual((len(c),len(c[0])),(2,72))
        self.assertEqual(c[0][:8],(1000,1000,0,0,0,0,0,0))
        self.assertEqual(c[1],(0,)*72)
        self.assertEqual(io.example(c,(1,-1),io.Decision((1,-1),1),True),(c[0],-1000))
        with self.assertRaises(ValueError):
            io.example(c,(1,-1),io.Decision((-1,1),1),True)
        with self.assertRaises(ValueError):
            io.example(c,(1,-1),io.Decision((1,-1),1),None)

    def test_scalar_fit(self):
        data = (((1000,)+(0,)*71,-1000),)
        a,b = io.fit(data)
        self.assertEqual(a,(-333333,)+(0,)*55)
        self.assertEqual(b,(-333333,)+(0,)*71)
        for bad in ((),(((1,)*71,1000),),(((0,)*72,1),)):
            with self.assertRaises(ValueError):
                io.fit(bad)

    def test_no_stale_outcome(self):
        model = io.Composer('w',(((1,1),-1),),(),self.beta,self.fit)
        ticket = model.issue((1,-1))
        for call in (model.state,lambda:model.without(0),lambda:model.issue((1,1)),
                     lambda:model.settle(replace(ticket),True),lambda:model.settle(ticket,1)):
            with self.assertRaises(ValueError):
                call()
        model.settle(ticket,None)
        self.assertEqual(model.state()[1],(1,3,2,2))
        with self.assertRaises(ValueError):
            model.settle(ticket,False)

    def test_repeated_withdrawal_is_a_fresh_local_fit(self):
        for width in (9,23):
            initial,offers,contacts,*_ = lab.task(24927,width,'betrieb',True)
            first,_,_ = lab.follow('betrieb',initial,offers,contacts,self.beta,self.fit)
            before = first.state()
            for index in (-1,True,2):
                with self.assertRaises(ValueError):
                    first.without(index)
            a,_ = first.without(1)
            b,log = a.without(0)
            local,reference,_ = lab.follow('betrieb',initial,(),contacts,self.beta,self.fit)
            self.assertEqual(before,first.state())
            self.assertEqual((log,b.state()),(reference,local.state()))
            self.assertNotEqual(b.state(),first.state())

    def test_one_width_independent_fit(self):
        self.assertEqual(len(self.fit[0]),56)
        self.assertEqual(len(self.fit[1]),72)
        for seed in (24928,26022):
            width = 9 if seed==24928 else 23
            row,job,answers = lab.trial(seed,True,self.beta,self.fit)
            self.assertEqual(row[1],width)
            self.assertEqual(len(set(lab.inputs(seed,width,'wartung'))),192)
            self.assertEqual(lab.ht.gp.lab.restart([job])[0],[list(map(list,answers))])

    def test_separate_training(self):
        for a,b in ((lab.EXAM,lab.TRAIN),(lab.TRAIN,lab.TRAIN),((25388,25388),lab.EXAM)):
            with self.assertRaises(ValueError):
                lab.run(a,b)
