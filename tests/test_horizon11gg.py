from dataclasses import replace
from itertools import product
from unittest import TestCase

from scripts import horizon11gg as lab
from vibeweights.assess11fa import Case
from vibeweights.shared11ff import Offer
from vibeweights.horizon11gg import Job, schedule


def job(deltas=(1.,2.),free=1.,risk=(0.,0.)):
    c = Case('yard','item','one','two',3,5,'pending',1,False,0.,0.)
    o = Offer(c,'keep',tuple(zip(('check','teach'),deltas,strict=True)))
    return Job((o,),(0,),(1.,),(free,),2.,1.,risk)


class Planning(TestCase):
    def test_brute_all_feasible_payment_pairs(self):
        items = (job(),job((4.,0.),risk=(.5,0.)),job((-2.,1.),-2.,(0.,1.)))
        # Signed actions encode the two phases independently of the optimizer.
        best = {}
        for path in product((0,-1,-2,1,2),repeat=3):
            bill = sum(i for i in path if i>0),-sum(i for i in path if i<0)
            score = 0.
            for x,item in zip(path,items,strict=True):
                if x:
                    p = item.risk[int(x<0)]
                    gain = item.offers[0].gains[abs(x)-1][1]
                    score += (1 if x<0 else 2)*((1-p)*gain-p*item.free_values[0])
            best[bill] = max(score,best.get(bill,-1000.))
        for bill in product(range(7),repeat=2):
            if bill not in best:
                with self.assertRaises(ValueError):
                    schedule(items,*bill)
                continue
            a,b = schedule(items,*bill)
            self.assertEqual((sum(map(lab.fee,a)),sum(map(lab.fee,b))-sum(map(lab.fee,a))),bill)
            value = 0.
            for j,(x,),(y,) in zip(items,a,b,strict=True):
                if x!='keep':
                    self.assertEqual(x,y)
                if y!='keep':
                    value += j.gain(0,dict(j.offers[0].gains)[y],int(x=='keep'))
            self.assertEqual(value,best[bill])

    def test_different_deadlines_reverse_initial_order(self):
        items = (replace(job((4.,4.)),later=2.),replace(job((3.,3.)),later=0.))
        a,b = schedule(items,1,1)
        self.assertEqual((a,b),((('keep',),('check',)),(('check',),('check',))))
        self.assertEqual(schedule(items,1,1,myopic=True)[0],(('check',),('keep',)))
        self.assertEqual(schedule(items,0,1,fixed=a),(a,b))

    def test_no_local_floor_and_equal_spelling_in_independent_jobs(self):
        items = (job((-2.,-3.)),job())
        self.assertEqual(schedule(items,2,0)[0],(('keep',),('teach',)))
        self.assertEqual(schedule(items,1,1)[1],(('check',),('check',)))

    def test_failure_costs_lost_free_answer(self):
        self.assertEqual(job(risk=(1.,1.)).gain(0,3.,0),-2.)
        self.assertEqual(job(free=-3.,risk=(1.,1.)).gain(0,1.,1),3.)

    def test_reject_ambiguous_jobs(self):
        j = job()
        for change in (dict(risk=(.5,True)),dict(risk=(1.1,0.)),dict(now=float('inf')),
                       dict(offers=(None,)),dict(shares=(.9,)),dict(later=3.),
                       dict(free_values=(float('nan'),)),dict(topics=(False,)),
                       dict(offers=j.offers*2,topics=(0,0),free_values=(1.,1.))):
            with self.assertRaises(ValueError):
                replace(j,**change)
        with self.assertRaises(ValueError):
            schedule((j,),0,1,fixed=(('teach',),))
        with self.assertRaises(ValueError):
            schedule((j,),0,1,fixed=(('bad',),))
        for n in (False,-1,1.0):
            with self.assertRaises(ValueError):
                schedule((j,),n,0)
        with self.assertRaises(ValueError):
            schedule((j,),1,0,fixed=(('check',),))

    def test_real_two_stage_purchase_respects_visibility(self):
        models = lab.fr.fit.load()
        item = next(lab.gc.cases([440]))
        def limited():
            for i,block in enumerate(lab.gc.traffic(440,item[1],item[-2])):
                self.assertTrue(hasattr(w,'early'))
                if i>=w.date:
                    self.assertTrue(hasattr(w,'late'))
                yield block
        w = lab.Work(models,lab.gc.load()[0],item,limited())
        before = w.parent.pack()
        with self.assertRaises(ValueError):
            w.observe(None)
        batch, = lab.group((w,),lab.gc.fy.load()[0])
        self.assertEqual(w.parent.pack(),before)
        self.assertTrue(w.seen)
        for row in batch[-1]:
            self.assertEqual(sum(row[:3]),640)
            self.assertEqual((row[7],row[11]),(batch[5]+batch[6],batch[6]))
        with self.assertRaises(ValueError):
            w.score()

    def test_changed_early_state_is_rejected(self):
        item = next(lab.gc.cases([440]))
        w = lab.Work(lab.fr.fit.load(),lab.gc.load()[0],item,lab.gc.traffic(440,item[1],item[-2]))
        w.start((w.first,),lab.fee(w.first))
        w.observe(lab.gc.fy.load()[0])
        w.early[w.first].replies.clear()
        with self.assertRaises(ValueError):
            w.commit(((w.first,w.list),))
