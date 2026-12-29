"""GS counterexamples across the paid FT boundary, choice and calibration."""
from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from scripts import inquiry11gs as study
from vibeweights import inquiry11gs as gs


class InquiryGuard(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.copies = study.gg.hosts()
        cls.head = study.gg2()
        cls.state, cls.host = study.workshop(cls.copies, 30960, 'absent', cls.head)
        cls.model = {k: [0]*n for k, n in gs.WIDTH.items()}

    def test_check_pays_for_the_option_even_on_rejection(self):
        state, host = study.workshop(self.copies, 30960, study.WORLDS[0], self.head)
        plan = next(q for q in gs.quotes(state, self.model) if q.kind == 'check')
        self.assertEqual(plan.cost, 2)
        original = study.question
        calls = []

        def observe(host, i, offset):
            calls.append((i, offset))
            return original(host, i, offset)

        with patch.object(study, 'question', observe):
            updated, accepted, lessons = study.transact(host, state, self.model, plan, {})
        self.assertIsNone(accepted)
        self.assertEqual(calls, [(plan.index, 0)])
        self.assertEqual(lessons[0][1], plan.action)
        self.assertEqual(updated, study.values(self.head, host.initial + lessons))
        self.assertNotIn('check', {p.kind for p in gs.quotes(self.state, self.model)})

    def test_equal_or_lower_budget_and_no_opposite_target(self):
        state, host = self.state, self.host
        for n in range(3):
            self.assertLessEqual(gs.best(state, self.model, n).cost, n)
        plan = next(q for q in gs.quotes(state, self.model) if q.kind == 'teach')
        _, accepted, lessons = study.transact(host, state, self.model, plan, {})
        self.assertIsNone(accepted)
        self.assertEqual(tuple(a for _, a, _ in lessons), (plan.action, gs.ACTIONS[1-gs.ACTIONS.index(plan.action)]))
        with self.assertRaises(ValueError):
            replace(plan, cost=1)
        with self.assertRaises(ValueError):
            study.transact(host, state, self.model, replace(plan, value=1), {})

    def test_cache_from_different_workshop_must_not_supply_a_paid_lesson(self):
        other, host = study.workshop(self.copies, 30961, 'absent', self.head)
        shared = {}
        first = next(q for q in gs.quotes(self.state, self.model) if q.kind == 'teach')
        second = next(q for q in gs.quotes(other, self.model) if q.kind == 'teach' and q.index == first.index)
        study.transact(self.host, self.state, self.model, first, shared)
        fresh = study.transact(host, other, self.model, second, {})
        with patch.object(study, 'question', wraps=study.question) as paid:
            try:
                reused = study.transact(host, other, self.model, second, shared)
            except ValueError:
                return
            self.assertEqual(paid.call_count, 2)
            self.assertEqual(reused, fresh)

    def test_forged_cache_cannot_replace_the_confirmed_action(self):
        state = self.state
        plan = next(q for q in gs.quotes(state, self.model) if q.kind == 'one')
        wrong = gs.ACTIONS[1-gs.ACTIONS.index(plan.action)]
        foreign = {(plan.index, 0): (study.WORDS[plan.index], wrong, 5)}
        with patch.object(study, 'question', wraps=study.question) as paid:
            try:
                _, _, lessons = study.transact(self.host, state, self.model, plan, foreign)
            except ValueError:
                return
            self.assertEqual(paid.call_count, 1)
            self.assertEqual(lessons[0][1], plan.action)
