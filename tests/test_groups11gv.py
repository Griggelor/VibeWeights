"""Payment, evidence isolation and label symmetries for GV."""
from unittest import TestCase

from scripts import groups11gv as lab
from vibeweights.advice11gf import Card, Model
from vibeweights.groups11gv import Cohort, neutral

C = Card((1, -1), False, True, 1, 0, False)


class Groups(TestCase):
    def test_booking_a_missing_reply_changes_only_the_exploration_queue(self):
        agents = Cohort(Model())
        cards, groups = (C,)*3, (0, 1, 2)
        plan, slot = agents.plan(groups, cards, limit=1)
        self.assertEqual((plan, slot), ((1, 0, 0), 0))
        keys, _ = agents.issue(groups, cards, plan, (0, 0, 0), limit=1)
        self.assertFalse(any(agent.all for agent in agents.agents.values()))
        plan2, pos = agents.plan(groups, cards, limit=1)
        self.assertEqual((plan2, pos), ((0, 1, 0), 1))
        agents.issue(groups, cards, plan2, (0, 1, 0), limit=1)
        reports = {k: (t.key, ((False, 3),)) for k, t in keys.items()}
        with self.assertRaises(ValueError):
            agents.settle({**reports, 2: reports[0]})
        self.assertFalse(any(agent.all for agent in agents.agents.values()))
        agents.settle(reports)
        self.assertEqual(agents.agents[0].all['reply', False, 1, False, 0], 1)
        self.assertEqual(agents.agents[1].all['paid', False, 1, False], 0)
        self.assertEqual(agents.plan(groups, cards, limit=1)[1], 2)

    def test_second_payment_is_protected_from_invalid_inputs(self):
        groups, cards = (0, 1, 2), (C,)*3
        customer = Cohort(Model())
        for plan, replies in [((1, 1, 0), (1, 1, 0)), ((1, 0, 0), (1, 0, -1))]:
            with self.assertRaises(ValueError):
                customer.issue(groups, cards, plan, replies, limit=1)
        self.assertFalse(customer.booked)
        self.assertEqual(customer.plan(groups, cards, limit=0), ((0, 0, 0), None))
        customer.booked.update({0: 8, 1: 8, 2: 8})
        self.assertEqual(customer.plan(groups, cards, limit=3), ((0, 0, 0), None))
        customer.replace(1, None)
        with self.assertRaises(ValueError):
            customer.plan(groups, cards, limit=1)
        customer.replace(1, 'new')
        self.assertEqual(customer.plan(groups, cards, limit=1), ((0, 1, 0), 1))

    def test_neutral_respects_own_and_suppresses_every_third_prior(self):
        card = Card((0, -1), True, False, 1, 2, True)
        before = Model.fit([(card, 1, 1, True, 20), (card, 2, 0, False, 7)])
        after = neutral(before)
        self.assertEqual(after.gain(card, 2), before.gain(card, 2))
        self.assertEqual(after.counts['usage', False], 27)
        self.assertEqual(after.gain(card, 1), -1000000)
        self.assertEqual(before.counts['paid', True, 1, True], 1)

    def test_paired_worlds_invert_only_rare_third_replies(self):
        observed = False
        for t in range(10):
            g, c, r, o, f = lab.batch(1256, t, True, False)
            g2, c2, s, o2, f2 = lab.batch(1256, t, True, True)
            self.assertEqual((g, c, o, f), (g2, c2, o2, f2))
            for k, card, a, b in zip(g, c, r, s):
                if card.own:
                    self.assertEqual(a(2), b(2))
                self.assertEqual(a(1), -b(1) if k == 2 else b(1))
                observed |= k == 2 and a(1) != 0
        self.assertTrue(observed)

    def test_neutral_source_can_relabel_signs_without_changing_actions(self):
        left = Cohort(Model(), groups=(0,))
        right = Cohort(Model(), groups=(0,))
        for t in range(12):
            if t >= 2:
                for agent in (left, right):
                    due = agent.agents[0].pending[0]
                    agent.settle({0: (due.key, ((bool(t % 2), 5),))})
            plan, pos = left.plan((0,), (C,), limit=1)
            self.assertEqual((plan, pos), right.plan((0,), (C,), limit=1))
            sign = (1 if t % 2 else -1) if plan[0] else 0
            x = left.issue((0,), (C,), plan, (sign,), limit=1)
            y = right.issue((0,), (C,), plan, (-sign,), limit=1)
            self.assertEqual(x[1], y[1])
            self.assertEqual(x[0][0].estimates, y[0][0].estimates)
