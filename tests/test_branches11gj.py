"""Independent GJ activation, counterfactual, history and restart checks."""
from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from scripts import branches11gj as lab
from vibeweights.branches11gj import Family, Forum
from vibeweights.specialists11gh import Expert, pin


class BranchTests(TestCase):
    def setUp(self):
        self.rows = tuple((w, c, (1, -1), (-1)**c) for w in 'ab' for c in (0, 1))
        local = Family.birth('self', self.rows)
        self.state = Forum('owner', (Family.birth('line', self.rows),), local)
        self.tasks = (('a', 0, (1, -1)), ('b', 1, (1, -1)))

    def test_recombination_uses_both_learned_materials(self):
        family = self.state.families[0]
        self.assertEqual(family.left.weights, (('a', (1, -1)), ('b', (1, -1))))
        self.assertEqual(family.merged().weights, (('a', (0, 0)), ('b', (0, 0))))
        self.assertEqual(family.merged(), Expert.train('line', 'line',
                         [(w, x, r) for w, _, x, r in self.rows]))
        self.assertNotEqual(family.left.source, family.right.source)
        with self.assertRaises(ValueError):
            replace(family, right=family.left)
        with self.assertRaises(ValueError):
            Family.birth('broken', self.rows[:-1])

    def test_delayed_outcome_bound_to_actions_route_and_generation(self):
        plan, stamp = self.state.propose(self.tasks)
        ok = (True, False)
        after, _, _ = self.state.settle(self.tasks, plan, ok, stamp)
        for args in ((self.tasks, plan[::-1], ok), (self.tasks[::-1], plan, ok),
                     (self.tasks, plan, (1, 0)), (self.tasks, plan, ok[:1])):
            with self.assertRaises(ValueError):
                self.state.settle(*args, stamp)
        with self.assertRaises(ValueError):
            after.settle(self.tasks, plan, ok, stamp)
        with self.assertRaises(ValueError):
            self.state.propose((self.tasks[0],)*2)
        with self.assertRaises(ValueError):
            self.state.propose((self.tasks[0],))
        with self.assertRaises(ValueError):
            replace(after, split=(('line', 'other'),))
        self.assertEqual(Forum.restore(after.pack(), pin(after.pack())), after)

    def test_toggle_only_one_route_against_complete_pairs(self):
        seed = 21037
        data = lab.assignments(seed)
        active = separate = ()
        for period in range(3):
            current, separate, _, _, report = lab.build(data, seed, 'change', period, active, separate)
            prior = replace(current, split=active)
            pilot = lab.tasks(data, period, False)
            truth = lab.labels(seed, 'change', period, pilot)

            def utility(keys):
                goals = replace(prior, split=tuple(sorted(keys))).solve(pilot)
                return sum(goals[j:j+2] == truth[j:j+2] for j in range(0, 48, 2))

            for key, (effect, _) in zip(current.keys(), report[5], strict=True):
                expected = utility(set(active) | {key}) - utility(set(active) - {key})
                self.assertEqual(effect, expected)
                self.assertEqual(key in current.split, expected > 0 or (expected == 0 and key in active))
            active = current.split

    def test_no_exposure_reuse_across_periods_and_isolated_restart(self):
        seed = 21000
        data = lab.assignments(seed)
        self.assertTrue(all(len(set(row)) == 510 for row in data.values()))
        report = lab.run([seed])
        self.assertEqual(len(report['rows']), 6)
        self.assertEqual(report['rows'][0][3:], report['rows'][3][3:])
        for row in report['rows']:
            before, after, _, control = row[3]
            self.assertEqual([int(after & ~before).bit_count(), int(before & ~after).bit_count()], row[4])
            self.assertEqual(after.bit_count(), control.bit_count())

    def test_numeric_equality_cannot_hide_a_changed_worker_type(self):
        real = lab.gh.restart
        for wrong in (bool, float):
            def injected(*args):
                answers, digest = real(*args)
                answers[0][0] = wrong(answers[0][0])
                return answers, digest
            with self.subTest(wrong=wrong), patch.object(lab.gh, 'restart', injected):
                with self.assertRaises(ArithmeticError):
                    lab.run([21000])
