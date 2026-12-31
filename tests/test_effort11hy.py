from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from unittest import TestCase

from scripts import effort11hy as lab
from scripts.clock11in import direct
from vibeweights import effort11hy as e
from vibeweights.anticipate11hx import Router
from vibeweights.choice11ht import Activity
from vibeweights.specialists11gh import dot

ZERO = ((0,)*20,)*4
EXTRA = ((0,)*20, (100,)+(0,)*19, (0,)*20, (0,)*20)


class Feedback(TestCase):
    def setUp(self):
        self.pupil = e.Learner('a',(2,-1))

    def test_exact_charge(self):
        start = self.pupil.snapshot()
        self.assertEqual(start.projected,(666667,-333333))
        ticket = self.pupil.issue((1,-1))
        self.assertEqual(ticket.answer,0)
        self.pupil.finish(ticket,False)
        state = self.pupil.snapshot()
        self.assertEqual(state.projected,(104167,229167))
        self.assertEqual(state.signals[3:10],(100,100,0,0,100,100,100))
        self.assertEqual(state.lessons,(((1,-1),-1),))

    def test_missing_is_not_a_label(self):
        start = self.pupil.snapshot()
        ticket = self.pupil.issue((1,1))
        with self.assertRaises(ValueError):
            self.pupil.finish(ticket,0)
        with self.assertRaises(ValueError):
            self.pupil.snapshot()
        self.pupil.finish(ticket,None)
        self.assertEqual(self.pupil.snapshot(),replace(start,signals=(100,100,100)+(0,)*17))
        with self.assertRaises(ValueError):
            self.pupil.finish(ticket,False)

    def test_repeated_or_mixed(self):
        with self.assertRaises(ValueError):
            self.pupil.issue((0,0))
        ticket = self.pupil.issue((1,1))
        with self.assertRaises(ValueError):
            self.pupil.issue((1,1))
        with self.assertRaises(ValueError):
            self.pupil.finish(replace(ticket),True)
        def submit(_):
            try:
                self.pupil.finish(ticket,True)
            except ValueError:
                return 0
            return 1
        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(pool.map(submit,range(16))),1)

    def test_fit_differences(self):
        x = (100,)+(0,)*19
        data = ((x,(5,7,5,4,0)),)
        self.assertEqual(tuple(r[0] for r in e.fit(data)),(4000,0,-2000,-10000))
        self.assertEqual(e.fit(data),e.fit(((x,(6,8,6,5,1)),)))
        for bad in ((),((x,(-1,)*5),),((x,(9,)*5),),((x,(True,)*5),)):
            with self.assertRaises(ValueError):
                e.fit(bad)


class Allocation(TestCase):
    def setUp(self):
        self.states = tuple(e.Learner(w,(1,0)).snapshot() for w in 'bdac')
        self.needs = dict(a=2,b=3,c=1,d=4)

    def choose(self,model=EXTRA,policy='priority',limit=2,turn=0):
        return e.schedule(self.states,self.needs,model,policy,limit,turn)

    def test_order_and_budget(self):
        plan = self.choose()
        self.assertEqual([(g.word,g.route) for g in plan],[('d',2),('b',2),('a',0),('c',0)])
        self.assertEqual(plan,e.schedule(self.states[::-1],self.needs,EXTRA,'priority',2))
        for bad in (-1,True,5):
            with self.assertRaises(ValueError):
                self.choose(limit=bad)
        with self.assertRaises(ValueError):
            e.schedule(self.states+self.states,self.needs,EXTRA,'priority',2)

    def test_alternating_control(self):
        sets = [{g.word for g in self.choose(policy='periodic',turn=t) if g.route>1}
                for t in (0,1)]
        self.assertEqual(sets,[set('ab'),set('cd')])

    def test_no_free_queries(self):
        for model,limit in ((ZERO,2),(EXTRA,0)):
            rows,bills = e.apply(self.states,self.needs,model,'priority',limit,
                                 lambda *_:self.fail('computed without value or grant'))
            self.assertEqual(sum(t[3] for t in bills),0)
            self.assertEqual(rows,dict.fromkeys('abcd',(1000000,0)))

    def test_bound_receipt(self):
        for f in (lambda s,_:e.Replay(replace(s),((1,1),)*3,1),
                  lambda s,_:e.Replay(s,((1,1),)*3,0),
                  lambda s,_:e.Replay(s,None,1),
                  lambda s,_:e.Replay(s,((1,1),)*2,1)):
            with self.assertRaises(ValueError):
                e.apply(self.states,self.needs,EXTRA,'priority',2,f)

    def test_discard_overdue(self):
        calls = []
        def too_late(s,expired):
            calls.append(s.word)
            return e.Replay(s,((0,100),)*3,1)
        rows,log = e.apply(self.states,self.needs,EXTRA,'priority',2,too_late,
                           expired=lambda:bool(calls))
        self.assertEqual(calls,['d'])
        self.assertEqual(log[:2],(('d',2,0,1),('b',2,0,0)))
        self.assertEqual(rows['d'],(1000000,0))


class Lab(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.beta = lab.ht.lab.coefficients()
        cls.router = Router(((0,)*24,)*9)
        cls.prep = lab.ht.prepare(24929,'nonuniform')

    def test_replay_matches_live_after_missing_outcomes(self):
        _,_,events = lab.stream(24929,'nonuniform','missing',self.prep)
        states,_ = lab.learn(self.prep,events,self.beta)
        calc = lab.invoice(self.prep,self.beta,self.router)
        self.assertEqual(sum(len(s.lessons) for s in states),30)
        for s in states:
            w = s.word
            m = Activity(self.prep[2][w],self.prep[3][w],self.beta,lab.ht.lab.SPACE,lab.ht.hl.LARGE)
            trace = []
            for x,label in events[w]:
                if label is not None:
                    t = m.issue(x)
                    success = t.decision.answer==label
                    trace.append(lab.ht.bits((*t.votes,t.decision.answer,success)))
                    m.settle(t,success)
            bill = calc(s,lambda:False)
            self.assertEqual(bill.work,len(s.lessons)+1)
            self.assertEqual(bill.rows,(m.panel[5].row,m.router.compile(m.panel),
                                        self.router.compile(m.panel,trace)))
            self.assertEqual(m.growing,s.projected)
            timeout = iter([False,False,True])
            self.assertEqual(calc(s,lambda:next(timeout)),e.Replay(s,None,2))

    def test_shortcut_clocks(self):
        _,_,events = lab.stream(24929,'nonuniform','noise',self.prep)
        states,_ = lab.learn(self.prep,events,self.beta)
        for mode,limit in (('hl',4),('project',0)):
            controls = direct(self.prep,events,self.beta,mode,lambda:False)
            rows,_ = e.apply(states,self.prep[0][3],ZERO,mode,limit,
                             lab.invoice(self.prep,self.beta,self.router))
            self.assertEqual(controls,(rows,limit,limit))

    def test_different_worlds_and_isolation(self):
        data = self.prep[0]
        final,changed,_ = lab.stream(24929,'nonuniform','axis',self.prep)
        self.assertEqual([sum(a!=b for a,b in zip(final[w],data[1][w])) for w in changed],[1,1])
        self.assertEqual(lab.stream(24929,'nonuniform','return',self.prep)[0],data[1])
        row,job,expected = lab.trial(24929,'nonuniform','novel',self.prep,self.beta,self.router,EXTRA)
        self.assertEqual(lab.ht.gp.lab.restart([job])[0],[list(map(list,expected))])
        self.assertEqual(len(row[7]),10)

    def test_splits(self):
        for wrong in ((lab.TEST,lab.TEST),(lab.TRAIN,lab.CLOCK),((25216,)*2,lab.TEST)):
            with self.assertRaises(ValueError):
                lab.run(*wrong)

    def test_equal_projection_different_lessons(self):
        from itertools import product
        from vibeweights.transfer11gz import Space
        from vibeweights.choice11ht import fuse
        def history(codes):
            return tuple((tuple(1 if i=='+' else -1 for i in code),1) for code in codes)
        a = history(('----','--+-','++-+'))
        b = history(('----','---+','+++-'))
        beta = (0,)*10
        space = Space(tuple(product((-1,1),repeat=4)))
        self.assertEqual(fuse(a,(),beta),fuse(b,(),beta))
        first = e.Learner.from_paid('a',a,(),beta).snapshot()
        second = e.Learner.from_paid('a',b,(),beta).snapshot()
        def restore(s,lessons):
            return e.replay(s,lessons,(),beta,space,space,self.router).rows[0]
        self.assertGreater(dot(restore(first,a),(-1,1,-1,1)),0)
        self.assertLess(dot(restore(second,b),(-1,1,-1,1)),0)
        with self.assertRaises(ValueError):
            restore(first,b)
        with self.assertRaises(ValueError):
            restore(replace(first,word='b'),a)

    def test_clock_stops_before_final_compilation(self):
        from unittest.mock import patch
        initial = self.prep[2]['betrieb']
        sources = self.prep[3]['betrieb']
        s = e.Learner.from_paid('betrieb',initial,sources,self.beta).snapshot()
        checks = iter((False,True))
        with patch.object(Router,'compile',side_effect=AssertionError('late invocation')):
            result = lab.invoice(self.prep,self.beta,self.router)(s,lambda:next(checks))
        self.assertEqual(result,e.Replay(s,None,1))

    def test_samples_do_not_favor_the_first_free_indices(self):
        from unittest.mock import patch
        # The old deterministic slice omitted the upper half of the feature cube.
        from random import Random
        groups = []
        class Observe(Random):
            def shuffle(self, items):
                super().shuffle(items)
                groups.append(tuple(items[:8]))
        with patch.object(lab,'Random',Observe):
            old = lab.training(24929,self.beta,self.router,ordered=True)
            self.assertEqual(groups,[])
            new = lab.training(24929,self.beta,self.router)
        self.assertEqual(old[:2],new[:2])
        self.assertNotEqual(old[2],new[2])
        self.assertEqual(len(groups),4)
        self.assertEqual({x[-1] for group in groups for x in group},{-1,1})
        self.assertTrue(all(len(set(group))==8 for group in groups))
