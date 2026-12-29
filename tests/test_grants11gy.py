from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from scripts import grants11gy as lab
from vibeweights.grants11gy import Rates, Budget, order


class Assignment(TestCase):
    def setUp(self):
        self.rates = Rates('a',((1,5),(2,9))),Rates('b',((1,3),(2,7)))

    def test_exact_choice_when_ratio_is_misleading(self):
        self.assertEqual(order(self.rates,2),(1,-1))
        self.assertEqual(order(self.rates,2,rule='equal'),(0,0))
        self.assertEqual(order(self.rates,2,rule='ratio'),(0,0))
        self.assertEqual(order((Rates('a',()),),2),(-1,))

    def test_stale_ticket_cannot_replace_the_actual_decision(self):
        b = Budget(self.rates,2,(1,-1))
        old = b.grants
        for slots in [(1,0),(-2,0),(False,0),(2,-1),(0,)]:
            with self.assertRaises(ValueError):
                b.revise(old,self.rates,slots)
            self.assertEqual(b.grants,old)
        new = b.revise(old,self.rates,(0,0))
        with self.assertRaises(ValueError):
            b.revise(old,self.rates,(0,0))
        for t in (old[0],new[1],replace(new[0]),Budget(self.rates,2,(0,0)).grants[0]):
            with self.assertRaises(ValueError):
                b.redeem('a',t)
        self.assertEqual(b.spent,0)
        self.assertEqual(b.redeem('a',new[0]),0)
        with self.assertRaises(ValueError):
            b.revise(new,self.rates,(0,0))
        with self.assertRaises(ValueError):
            b.close()
        b.redeem('b',new[1])
        self.assertEqual(b.close(),2)

    def test_competing_redemptions(self):
        b = Budget(self.rates,2,(1,-1))
        def attempt(_):
            try:
                return b.redeem('a',b.grants[0])
            except ValueError:
                return None
        with ThreadPoolExecutor(4) as threads:
            results = list(threads.map(attempt,range(16)))
        self.assertEqual(results.count(1),1)
        self.assertEqual(b.spent,2)
        b.redeem('b',b.grants[1])
        self.assertEqual(b.close(),2)

    def test_reject_duplicate_and_untyped_bids(self):
        for bids in (((1,True),),((0,-1),),((1.0,1),),([1,1],),None):
            with self.assertRaises(ValueError):
                Rates('abc',bids)
        for rates,cap in [(self.rates*2,4),((),4),(self.rates,False)]:
            with self.assertRaises(ValueError):
                order(rates,cap)

    def test_no_retry_after_interrupted_external_call(self):
        desk = lab.Desk(*lab.lab.workshop(lab.lab.gg.hosts(),38000,'shared',lab.lab.gg2()),lab.load())
        b = Budget((desk.current,),1,(0,))
        ticket, = b.grants
        with patch.object(lab.lab,'transact',side_effect=RuntimeError('interrupted')) as call:
            with self.assertRaises(RuntimeError):
                desk.settle(b,ticket)
            with self.assertRaises(ValueError):
                desk.settle(b,ticket)
            self.assertEqual(call.call_count,1)
        self.assertEqual(b.spent,1)

    def test_actual_ft_receivers_and_replay_are_deterministic(self):
        a,b = lab.run([38000]),lab.run([38000])
        self.assertEqual(a,b)
        for _,limit,group in a['rows']:
            self.assertLessEqual(sum(r[1][2] for _,r in group),limit)
            for name,r in group:
                self.assertEqual(r[1][2],r[7][2])
                if name=='absent':
                    self.assertTrue(all(not v[3] for v in r))
                if not r[1][3]:
                    self.assertEqual(r[1],r[-1])
                for v in r:
                    self.assertEqual(v[5]-r[0][5],v[7]-v[8])
                    self.assertEqual((v[4]^r[0][4]).bit_count(),v[6])

    def test_malformed_replay_aborts_before_ft_examination(self):
        with patch.object(lab.lab.go,'isolated',return_value=[]),patch.object(lab.lab,'evaluate') as verify:
            with self.assertRaises(ValueError):
                lab.run([38000])
            verify.assert_not_called()
