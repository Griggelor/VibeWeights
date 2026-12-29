"""GM stand-alone loading, receipt scope, removals and triple accounting."""
from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from scripts import fused11gm as lab
from vibeweights import fused11gm as gm
from vibeweights.specialists11gh import Expert, Team


class FusedTests(TestCase):
    def setUp(self):
        self.home = Expert.build('local', 'own', {'a': (0, 1), 'b': (1,)})
        self.team = Team.build('owner', (), self.home)
        self.raw = gm.Head.build({'a': (1, 1)}).pack()
        self.stamp = gm.approval(self.team, 'A', 'family', ('a',), self.raw)

    def test_order_and_receiver_cannot_change(self):
        for state, source, origin, scope, data in (
                (replace(self.team, owner='other'), 'A', 'family', ('a',), self.raw),
                (self.team, 'B', 'family', ('a',), self.raw),
                (self.team, 'A', 'other', ('a',), self.raw),
                (self.team, 'A', 'family', ('b',), self.raw),
                (self.team, 'A', 'family', ('a',), self.raw+b' ')):
            with self.assertRaises(ValueError):
                gm.install(state, source, origin, scope, data, self.stamp)
        received = gm.install(self.team, 'A', 'family', ('a',), self.raw, self.stamp)
        for state in (received, received.remove_source('A')):
            renewed = gm.approval(state, 'A', 'family', ('a',), self.raw)
            with self.assertRaises(ValueError):
                gm.install(state, 'A', 'family', ('a',), self.raw, renewed)

    def test_untrusted_or_noncanonical_head_is_not_loadable(self):
        for raw in (b'[]', b'null', self.raw+b' ', b'["gm-linear-1",[["a",[true]]]]',
                    b'["gm-linear-1",[["a",[2]],["a",[2]]]]'):
            with self.assertRaises(ValueError):
                gm.Head.restore(raw, gm.pin(raw))
        with self.assertRaises(ValueError):
            gm.Head.restore(self.raw, 'missing')
        with self.assertRaises(ValueError):
            gm.Head.build({'a': [1, 0]})
        with self.assertRaises(ValueError):
            gm.fuse(self.home).solve((('a', (1,)),))
        with self.assertRaises(ValueError):
            gm.fuse(self.home).score('unknown', (1,))

    def test_install_checks_live_scope_and_feature_width(self):
        for scope, values in ((('b',), {'a': (1, 2)}), (('a',), {'a': (1,)}), (('other',), {'other': (1,)})):
            data = gm.Head.build(values).pack()
            approval = gm.approval(self.team, 'A', 'family', scope, data)
            with self.assertRaises(ValueError):
                gm.install(self.team, 'A', 'family', scope, data, approval)

    def test_triple_credit_requires_all_three(self):
        goals = [0]*96
        plan = list(goals)
        for i in (0, 24, 25, 29, 95):
            plan[i] = 1
        singles, triples = lab.evaluate(goals, [plan])
        self.assertEqual(int(singles[0], 16), (1 << 24)-2)
        self.assertEqual(int(triples[0], 16), (1 << 23)-4)

    def test_worker_sees_only_coefficients_after_both_teaching_steps(self):
        restart = lab.restart
        calls = []

        def observe(jobs):
            calls.append([len(group) for group, _ in jobs])
            for group, tasks in jobs:
                self.assertEqual(len(tasks), 96)
                for data, digest in group:
                    head = gm.Head.restore(data.encode(), digest)
                    self.assertEqual(len(head.weights), 4)
                    self.assertNotIn('line-', data)
                    self.assertNotIn('teacher-', data)
            return restart(jobs)

        with patch.object(lab, 'restart', observe):
            data = lab.run([22000])
        self.assertEqual(calls, [[6]*4, [1]*4, [3]*2])
        self.assertEqual(len(data['nested']), 2)

    def test_numeric_equality_cannot_hide_a_changed_worker_type(self):
        real = lab.restart
        for wrong in (bool, float):
            def injected(*args):
                answers, digest = real(*args)
                answers[0][0][0] = wrong(answers[0][0][0])
                return answers, digest
            with self.subTest(wrong=wrong), patch.object(lab, 'restart', injected):
                with self.assertRaises(ArithmeticError):
                    lab.run([22000])
