"""Private FT decisions, payment binding, visibility and isolated inference."""
from dataclasses import replace
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from scripts import classroom11hb as lab
from vibeweights import classroom11hb as hb


def contact(seen,counts,agrees):
    return hb.Feedback(hb.gu.Report(seen,counts),agrees)


class ValueTest(TestCase):
    def test_receipt_not_confounded_with_bad_advice(self):
        unknown = contact((True,)*4+(False,)*4,(1,)*4+(0,)*4,255)
        wrong = contact((True,)*8,(1,)*4+(0,)*4,255)
        self.assertEqual(hb.forecast((unknown,),'adaptive'),(0,(50,50,83)))
        self.assertEqual(hb.forecast((wrong,),'adaptive'),(0,(90,50,50)))
        self.assertEqual(hb.forecast((unknown,),'blind'),hb.forecast((wrong,),'blind'))
        self.assertEqual(hb.forecast((replace(unknown,agrees=None),),'adaptive'),(0,(50,50,50)))
        for mask in (-1,True,256):
            with self.assertRaises(ValueError):
                replace(unknown,agrees=mask)

    def test_window_choice_responds_to_observed_reversal(self):
        good,bad = [contact((True,)*8,(v,)*8,255) for v in (1,0)]
        self.assertEqual(hb.forecast((good,)*5,'adaptive')[0],0)
        history = (good,good,bad,bad,bad)
        self.assertEqual(hb.forecast(history,'adaptive'),(1,(94,50,6)))
        self.assertEqual(hb.forecast(history,'short'),(1,(94,50,6)))
        self.assertEqual(hb.forecast(history,'blind'),(1,(94,50,6)))

    def test_pure_treatment_contrasts_and_centering(self):
        # Independent intercept-only solution. Ridge coefficient is
        # sum(target)/(n+32). Wait=0, lesson=1, import=2.
        vectors = ((100,)+(0,)*11,)*3
        offers = [(1000000,vectors),(3000000,vectors)]
        samples = [(offers,k,y) for k,y in enumerate((16,18,23))]
        fitted = hb.learn(samples)
        for pair in fitted.values():
            self.assertEqual(pair[0],(round(3000000/35),)+(0,)*11)
            self.assertEqual(pair[1],(round(9000000/35),)+(0,)*11)
        self.assertEqual(hb.learn([(o,k,y+5) for o,k,y in samples]),fitted)
        for bad in ((offers,True,2),(offers,-1,2),(offers,3,2),(offers,0,False),(offers,0,81)):
            with self.assertRaises(ValueError):
                hb.learn([bad])

    def test_own_bid_and_displacement_corrections_are_separate(self):
        state = hb.gs.State((0,)*4,(0,)*4,((-1,)*4,),(4,2,1,1))
        options = hb.shortlist(state,lab.prior.load())
        self.assertEqual([p.kind for p in options],['one','import','teach','check'])
        beta = ((10,)+(0,)*11,(-20,)+(0,)*11)
        for disabled,expected in ((False,[10,-10,10,-10]),(True,[0,-20,0,-20])):
            result = hb.corrected(state,options,(50,50,50),beta,nowait=disabled)
            self.assertEqual([x-p.value for x,p in zip(result,options,strict=True)],expected)
        with self.assertRaises(ValueError):
            hb.corrected(state,options,(50,50,50),((False,)*12,)*2)

    def test_global_allocations_match_enumeration(self):
        groups = (((1,7),(2,8)),((1,-1),(2,21)),((1,11),(2,18)),((1,0),(2,-9)))
        quotes = tuple(hb.gy.Rates(str(i),v) for i,v in enumerate(groups))
        def result(slots):
            prices = [v[i] for i,v in zip(slots,groups,strict=True) if i!=-1]
            return sum(p[1] for p in prices),-sum(p[0] for p in prices)
        for cap in range(9):
            chosen = lab.allocate('joint',quotes,(cap,),None)
            self.assertEqual(result(chosen),max(result(s) for s in product((-1,0,1),repeat=4)
                                                if -result(s)[1]<=cap))
        self.assertEqual(lab.allocate('equal',quotes,(1,)*4,None),(0,-1,0,-1))


class ClassroomTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.copies,cls.head,cls.policy = lab.gg.hosts(),lab.lab.gg2(),lab.prior.load()

    def setUp(self):
        self.student = replace(lab.start(self.copies,384),arm='own',
                               history=(contact((True,)*8,(1,)*8,None),))
        self.room = lab.Room(self.copies,384,1,self.head,self.policy)

    def test_wrong_mirrored_host_and_lesson_binding(self):
        # The second application host is mirrored. Keeping its roles for
        # a lesson generated under the stable seed fails the FT contract.
        self.assertIsNot(self.room.teacher.reader,self.room.school.reader)
        menu = self.room.menu(self.student,'own',None)[0]
        bad = lab.lab.Host(self.room.school,self.room.root,self.room.head,
                           self.student.lessons,menu.state)
        with self.assertRaisesRegex(ArithmeticError,'invalid FT response'):
            for j in range(4):
                lab.lab.question(bad,j,0)
        ledger = hb.gy.Budget((menu.quote,),2,(1,))
        paid,after,_ = self.room.buy(menu,ledger,ledger.grants[0],self.student,'own')
        self.assertEqual((paid[2],ledger.close(),len(after.lessons)),(2,2,8))

    def test_foreign_revision_and_same_price_forgery_do_not_charge(self):
        self.student = replace(self.student,arm='flex')
        stale = self.room.menu(self.student,'flex',None)[0]
        menu = self.room.menu(self.student,'flex',None)[0]
        ledger = hb.gy.Budget((menu.quote,),2,(0,))
        other = replace(self.student,history=(contact((False,)*8,(0,)*8,None),))
        for m,s in ((stale,self.student),(replace(menu),self.student),(menu,other)):
            with self.assertRaises(ValueError):
                self.room.buy(m,ledger,ledger.grants[0],s,'flex')
            self.assertEqual(ledger.spent,0)
        foreign = hb.gy.Budget((replace(menu.quote),),2,(0,))
        with self.assertRaises(ValueError):
            self.room.buy(menu,foreign,foreign.grants[0],self.student,'flex')
        self.assertEqual(foreign.spent,0)
        self.room.buy(menu,ledger,ledger.grants[0],self.student,'flex')
        with self.assertRaises(ValueError):
            self.room.buy(menu,ledger,ledger.grants[0],self.student,'flex')

    def test_reissue_after_settlement_cannot_obtain_a_second_lesson(self):
        menu = self.room.menu(self.student,'own',None)[0]
        ledger = hb.gy.Budget((menu.quote,),2,(0,))
        self.room.buy(menu,ledger,ledger.grants[0],self.student,'own')
        self.assertEqual(ledger.close(),1)
        with self.assertRaises(ValueError):
            self.room.menu(self.student,'own',None)

    def test_delayed_withdrawal_after_new_personal_lesson(self):
        student = replace(self.student,overlay=(1,1234567))
        menu = self.room.menu(student,'own',None)[0]
        ledger = hb.gy.Budget((menu.quote,),1,(0,))
        _,after,(active,mean,removed) = self.room.buy(menu,ledger,ledger.grants[0],student,'own')
        self.assertEqual(active[1],1234567)
        self.assertEqual(removed,lab.lab.values(self.head,after.lessons))
        self.assertEqual(after.overlay,(None,None))
        self.assertNotEqual(active,mean)
        self.assertNotEqual(active,removed)

    def test_invisible_scores_cannot_move_training_targets(self):
        baseline = list(lab.train_one(self.copies,384,self.head,self.policy))
        apply = lab.gg.apply
        def hidden(school,role,case,action,exam):
            hits,visible = apply(school,role,case,action,exam)
            return 500-hits,visible
        with patch.object(lab.gg,'apply',hidden):
            replay = list(lab.train_one(self.copies,384,self.head,self.policy))
        self.assertEqual(replay,baseline)
        self.assertEqual(len(replay),3)

    def test_fresh_demand_and_switches_are_executed(self):
        for n in (384,416):
            timeline = [lab.scenario(n,t) for t in range(6)]
            self.assertEqual(len({r[0] for r in timeline}),2 if n==384 else 3)
            for x,y in zip(timeline,timeline[1:]):
                self.assertEqual(y[1][x[1].index(4)],1)
                self.assertEqual(x[1][y[1].index(4)],1)
        for invalid in ((True,0),(1,False),(1,6)):
            with self.assertRaises(ValueError):
                lab.scenario(*invalid)

    def test_actual_isolated_workflow_and_receipt_adapter(self):
        report = lab.run((0,),(0,),(0,),development=True)
        self.assertTrue(report['development'])
        records = list(lab.receipts(report))
        self.assertEqual(len(set(k for k,*_ in records)),48)
        self.assertEqual(records[0][0],'hb-exam-0-0-0')
        self.assertEqual(records[-1][0],'hb-transfer-0-5-3')
        for k,buy,cost,right in records:
            self.assertIs(buy,cost>0)
            self.assertTrue(0<=right<=40)
        self.assertEqual(sum(r[2] for r in records),
                         sum(v['totals'][0][1] for v in report['summary'].values()))
        for _,_,_,_,desks in report['rows']:
            for *_,arms in desks:
                self.assertEqual(arms[0][2],arms[7][2])
                self.assertTrue(all(r[0]<=2 for r in arms[6:9]))
                self.assertEqual(arms[0][:4],arms[-1][:4])
        with self.assertRaises(ValueError):
            list(lab.receipts(dict(report,arms=())))
        with self.assertRaises(ValueError):
            lab.run(train=(True,),development=True)
