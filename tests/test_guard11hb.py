"""Cross-check HB at the actual Room -> GY -> GS boundary using development pupils."""
from dataclasses import replace
from itertools import product
from unittest import TestCase

from scripts import classroom11hb as hb


class ClassroomGuard(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.copies = hb.gg.hosts()
        cls.head, cls.policy = hb.lab.gg2(), hb.prior.load()

    def room(self, n=400, t=0):
        return hb.Room(self.copies, n, t, self.head, self.policy)

    def test_foreign_student_cannot_obtain_menu(self):
        with self.assertRaises(ValueError):
            self.room().menu(hb.start(self.copies, 401), 'flex', None)

    def test_never_attended_first_period(self):
        with self.assertRaises(ValueError):
            self.room(t=1).menu(hb.start(self.copies, 400), 'flex', None)

    def test_identical_fee_does_not_authorize_another_classrooms_lesson(self):
        room = self.room()
        student = hb.start(self.copies, 400)
        menu = room.menu(student, 'flex', None)[0]
        other = self.room(402).menu(hb.start(self.copies, 402), 'flex', None)[0]
        self.assertNotEqual(menu.options[1].index, other.options[1].index)
        forged = replace(menu, state=other.state, options=other.options)
        budget = hb.gy.Budget((menu.quote,), 1, (1,))
        for wrong in (other, forged, replace(menu)):
            with self.assertRaises(ValueError):
                room.buy(wrong, budget, budget.grants[0], student, 'flex')
            self.assertEqual(budget.spent, 0)
        charge, _, _ = room.buy(menu, budget, budget.grants[0], student, 'flex')
        self.assertEqual(charge, [3, 0, 1, 0])
        self.assertEqual(budget.close(), 1)

    def test_same_catalog_cannot_be_charged_twice_with_two_live_budgets(self):
        room, student = self.room(), hb.start(self.copies, 400)
        menu = room.menu(student, 'flex', None)[0]
        first, second = [hb.gy.Budget((menu.quote,), 1, (0,)) for _ in range(2)]
        room.buy(menu, first, first.grants[0], student, 'flex')
        with self.assertRaises(ValueError):
            room.buy(menu, second, second.grants[0], student, 'flex')
        self.assertEqual((first.close(), second.spent), (1, 0))

    def test_reissue_invalidates_old_right_without_touching_other_arm(self):
        room, student = self.room(), hb.start(self.copies, 400)
        old, own, new = (room.menu(student, arm, None)[0] for arm in ('flex', 'own', 'flex'))
        ledger = hb.gy.Budget((old.quote,), 1, (0,))
        for current in (old, new):
            with self.assertRaises(ValueError):
                room.buy(current, ledger, ledger.grants[0], student, 'flex')
        self.assertEqual(ledger.spent, 0)
        for arm, menu in (('flex', new), ('own', own)):
            budget = hb.gy.Budget((menu.quote,), 1, (0,))
            room.buy(menu, budget, budget.grants[0], student, arm)
            self.assertEqual(budget.close(), 1)

    def test_four_actual_catalogs_attain_exhaustive_maximum(self):
        menus = [self.room(n).menu(hb.start(self.copies, n), 'flex', None)[0] for n in range(400, 404)]
        quotes = tuple(m.quote for m in menus)
        entries = [((0, 0), *q.bids) for q in quotes]
        for cap in range(9):
            chosen = hb.allocate('flex', quotes, (cap,), ())
            selected = [rows[j+1] for rows, j in zip(entries, chosen, strict=True)]
            self.assertLessEqual(sum(p for p, _ in selected), cap)
            optimum = max(sum(v for _, v in batch) for batch in product(*entries)
                          if sum(p for p, _ in batch) <= cap)
            self.assertEqual(sum(v for _, v in selected), optimum)
