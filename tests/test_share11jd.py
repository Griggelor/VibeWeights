import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from math import sumprod
import numpy as np
from vibeweights import share11jd as jd
import share11jd as app


class Participation(unittest.TestCase):
    def setUp(self):
        self.rows = (((2,3),1),((-3,-1),-1),((1,-1),-1),((-2,4),1))
        self.extra = (((1,2),1),((-2,0),-1),((3,-1),-1),((0,-2),-1))
        self.state = jd.Snapshot((2,1),(('a',(1,2)),('b',(-2,1))),self.rows)
        self.beta = app.jc.frozen()
        self.rule = (5000000,)+(0,)*(jd.WIDTH-1)

    def test_held_is_only_known_after_receipt(self):
        t = jd.Trial(self.state,self.beta)
        q,_=t.ask((1,2))
        with self.assertRaises(RuntimeError):
            t.snapshot()
        with self.assertRaises(RuntimeError):
            t.ask((-2,0))
        for bad in (None,1,'yes'):
            with self.assertRaises(ValueError):
                t.close(q,bad)
        with self.assertRaises(ValueError):
            t.close(replace(q),True)
        t.close(q,True)
        self.assertEqual(t.snapshot().examples,self.rows+self.extra[:1])
        with self.assertRaises(ValueError):
            t.close(q,True)
        with self.assertRaises(ValueError):
            t.ask((1,2))

    def test_live_forecasts(self):
        t=jd.Trial(self.state,self.beta)
        q,b=t.ask((1,2))
        self.assertEqual(q.answer,0)
        self.assertIn(b,(0,1))
        t.close(q,False)
        self.assertEqual(t.snapshot().examples[-1],((1,2),-1))

    def test_concurrent_replies(self):
        t=jd.Trial(self.state,self.beta)
        q,_=t.ask((1,2))
        def attempt(_):
            try:
                t.close(q,True)
                return True
            except ValueError:
                return False
        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(pool.map(attempt,range(16))),1)
        self.assertEqual(len(t.snapshot().examples),5)

    def test_conflicts_only(self):
        a,b=jd.Decision((1,2),0),jd.Decision((1,2),1)
        self.assertEqual(jd.outcome(a,1,True),1000)
        self.assertEqual(jd.outcome(b,0,False),0)
        self.assertIsNone(jd.outcome(a,0,True))
        for bit,ok in ((0,None),(True,True),(2,False)):
            with self.assertRaises(ValueError):
                jd.outcome(a,bit,ok)
        with self.assertRaises(ValueError):
            jd.fit([((0,)*jd.WIDTH,None)])

    def test_copy_and_revocation(self):
        row=self.state.offers[0][1]
        duplicate=replace(self.state,offers=self.state.offers+(('dup',row),))
        def build(r):
            return jd.assemble(r,self.extra,self.beta)
        self.assertEqual(build(duplicate),build(self.state))
        self.assertEqual(build(duplicate.without('a')),build(self.state))
        self.assertEqual(build(duplicate.without('a').without('dup')),build(self.state.without('a')))
        self.assertEqual(build(self.state),build(replace(self.state,offers=self.state.offers[::-1])))

    def test_fallback(self):
        e=jd.assemble(self.state.without('a').without('b'),self.extra,self.beta)
        self.assertEqual(e.fraction(self.rule),1000)
        self.assertEqual(len(set(e.candidates(self.rule))),1)
        self.assertEqual(e.candidates(self.rule)[0],jd.assemble(self.state,self.extra,self.beta).candidates(self.rule)[5])

    def test_bounds_and_cost(self):
        e=jd.assemble(self.state,self.extra,self.beta)
        self.assertEqual(e.fraction(self.rule),500)
        self.assertEqual(e.fraction(tuple(-i for i in self.rule)),0)
        self.assertEqual(e.fraction(tuple(3*i for i in self.rule)),1000)
        self.assertEqual(e.candidates(self.rule)[0],e.candidates(self.rule)[3])
        for k in (-1,1001,False):
            with self.assertRaises(ValueError):
                jd.mix((1,),(2,),k)
        with self.assertRaises(ValueError):
            jd.assemble(self.state,self.rows,self.beta)

    def test_regression_orthogonal_solution(self):
        row=(100,)+(0,)*(jd.WIDTH-1)
        rule,n=jd.fit([(row,1000),(row,0),(row,None)])
        self.assertEqual((n,rule[0]),(2,round(10**11/2020000)))
        self.assertEqual(rule[1:],(0,)*(jd.WIDTH-1))

    def test_rare_and_mixed(self):
        for seed in range(27576,27592):
            rare,layout=app.mixed(seed)
            self.assertEqual(set(i for _,i in layout),set(range(7)))
            self.assertTrue(all(n==5 for (n,_),pair in zip(layout,app.lab.PAIRS) if rare in pair))

    def test_signal_before_observation(self):
        e=jd.assemble(self.state,self.extra,self.beta)
        x=(1,-5)
        t,other=e.signal(x)
        self.assertEqual(t.answer,int(sumprod(e.own,x)<0))
        self.assertEqual(other,int(sumprod(e.external,x)<0))
        with self.assertRaises(ValueError):
            e.signal((0,0))

    def test_disjoint_data(self):
        rng=np.random.default_rng(44)
        x=rng.integers(0,16,(1000,9))
        y=np.arange(1000)%10
        lesson=app.select(27536,x,y)
        for n in (5,21):
            a,b,c=app.batches(lesson,0,n,True)
            self.assertEqual(len({t for t,_ in (*a,*b,*c)}),2*n+16)
        with self.assertRaises(ArithmeticError):
            app.select(27536,x*0,y)

    def test_absence_cannot_create_phantom_conflicts(self):
        empty=self.state.without('a').without('b')
        t=jd.Trial(empty,self.beta)
        ticket,other=t.ask((-1,-1))
        self.assertEqual(ticket.answer,other)
        e=jd.assemble(empty,self.extra,self.beta)
        self.assertEqual(e.features[4],100)
        self.assertEqual(e.features[6],jd._accuracy(e.own,self.rows+self.extra))
        for x in ((1,0),(-1,0),(0,1),(0,-1)):
            a,b=e.signal(x)
            self.assertIsNone(jd.outcome(a,b,False))

    def test_removal_waits_for_receipt(self):
        t=jd.Trial(self.state,self.beta)
        ticket,_=t.ask((1,2))
        with self.assertRaises(RuntimeError):
            t.withdraw('a')
        t.close(ticket,True)
        t.withdraw('a')
        self.assertEqual(t.snapshot(),replace(self.state.without('a'),examples=self.rows+self.extra[:1]))
        t.withdraw('b')
        q,other=t.ask((-2,0))
        self.assertEqual(q.answer,other)
