"""Crossed private rights and exhaustive checks of a full GY group."""
from itertools import product
import unittest

from scripts import grants11gy as gy


class GrantGuard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        model = gy.load()
        head, copies = gy.lab.gg2(), gy.lab.gg.hosts()
        cls.desks = tuple(gy.Desk(*gy.lab.workshop(copies,38000+j,w,head),model)
                          for j,w in enumerate(gy.lab.WORLDS))
        cls.other = gy.Desk(*gy.lab.workshop(copies,38000,'absent',head),model)

    def test_same_site_wrong_offer_at_identical_price(self):
        desk = self.desks[0]
        self.assertEqual(desk.options[2].kind,'import')
        self.assertEqual(self.other.options[2].kind,'one')
        self.assertEqual(self.other.options[2].cost,desk.options[2].cost)
        bill = gy.Budget((desk.current,),1,(2,))
        token = bill.grants[0]
        with self.assertRaises(ValueError):
            self.other.settle(bill,token)
        self.assertEqual(bill.spent,0)
        desk.settle(bill,token)
        self.assertEqual(bill.close(),1)

    def test_reordered_public_values_cannot_authorize_another_question(self):
        desk = self.desks[0]
        fake = gy.Rates(desk.owner,tuple(reversed(desk.current.bids)))
        slot = 6
        self.assertEqual(desk.current.bids[slot][0],fake.bids[slot][0])
        self.assertLess(desk.current.bids[slot][1],0)
        self.assertGreater(fake.bids[slot][1],0)
        for initial in (False,True):
            bill = gy.Budget((fake if initial else desk.old,),2,(slot,))
            if not initial:
                bill.revise(bill.grants,(fake,),(slot,))
            with self.assertRaises(ValueError):
                desk.settle(bill,bill.grants[0])
            self.assertEqual(bill.spent,0)

    def test_optimum_and_scope_against_independent_enumeration(self):
        for limit in (4,6):
            _,_,_,arms = gy.selections(self.desks,limit)
            for index,forbidden in ((1,()),(5,('check',)),(6,('import','check'))):
                choices = [[(0,0)]+[(p.cost,p.value) for p in d.options if p.kind not in forbidden]
                           for d in self.desks]
                maximum = max(sum(v for _,v in batch) for batch in product(*choices)
                              if sum(c for c,_ in batch)<=limit)
                selected = [d.options[i] for i,d in zip(arms[index],self.desks,strict=True) if i>=0]
                self.assertEqual(sum(p.value for p in selected),maximum)
                self.assertLessEqual(sum(p.cost for p in selected),limit)
                self.assertFalse(any(p.kind in forbidden for p in selected))
            for d,chosen,own in zip(self.desks,arms[1],arms[7],strict=True):
                if chosen < 0:
                    self.assertEqual(own,-1)
                else:
                    self.assertEqual(d.options[own].cost,d.options[chosen].cost)
                    self.assertIn(d.options[own].kind,('one','teach'))
