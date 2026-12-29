"""Small real GD study and boundary checks independent of archived results."""
import json
from unittest import TestCase
from unittest.mock import patch

from scripts import local11gd as experiment
from vibeweights import local11gd as gd
from vibeweights.assess11fa import encode, pin
from vibeweights.meaning11ft import fit, choose


class Local(TestCase):
    def setUp(self):
        self.rows = (('wartung heute', 'geprueft', 1),
                     ('wartung morgen', 'freigegeben', 3),
                     ('diagnose heute', 'geprueft', 3))
        self.model = gd.fit([(self.rows[:i], row) for i, row in enumerate(self.rows)])

    def test_action_and_word_order_symmetry(self):
        mirrored = [(h, gd.ACTIONS[1-gd.ACTIONS.index(a)], r) for h, a, r in self.rows]
        for hint in experiment.HINTS:
            a, p, support = gd.forecast(self.rows, hint, self.model)
            b, q, counts = gd.forecast(mirrored[::-1], ' '.join(hint.split()[::-1]), self.model)
            self.assertEqual(a, {k: -v for k, v in b.items()})
            self.assertEqual(p, {k: gd.UNIT-v for k, v in q.items()})
            self.assertEqual(counts, support)
            self.assertEqual(gd.ACTIONS[int(a['word'] < 0)], choose(fit(self.rows)[0], hint))
        self.assertEqual(gd.scores([], 'morgen betrieb', self.model), dict.fromkeys(gd.ARMS, 0))

    def test_reject_invalid_lecture_and_coefficients(self):
        for row in [('wartung heute', 'freigegeben', True), ('wartung heute', 'geprueft', 2),
                    ('wartung heute', 'auslassen', 0), ('morgen heute', 'geprueft', 3)]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                gd.scores([row], 'morgen wartung', self.model)
        for value in (True, 1.0, '1'):
            self.model['weight'][0][0] = value
            with self.assertRaises(ValueError):
                gd.scores([], 'morgen betrieb', self.model)

    def test_authenticated_replay_rejects_bad_cells_and_extra_input(self):
        (heads, hints), _ = experiment.prepare(self.rows, self.model)
        message, expected = heads[-1]
        cells = json.loads(message)
        self.assertEqual(len(cells), 8)
        with self.assertRaises(ValueError):
            gd.predict(encode(cells[::-1]), expected, hints)
        for invalid in [cells[:-1], cells+[self.rows], [[0, -1]]*8,
                        [[True, 0]]*8, [[1, gd.UNIT+1]]*8, [[0, 0, 'exam']]*8]:
            raw = encode(invalid)
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                gd.predict(raw, pin(raw), hints)

    def test_calibration_and_exam_partitions(self):
        for group in ((), (13152,), (13153.0,), (13154, 13154), (13217,)):
            with self.subTest(group=group), self.assertRaises(ValueError):
                experiment.run(group, [13025])
        for group in ((), (13024,), (13025.0,), (13026, 13026), (13153,)):
            with self.subTest(group=group), self.assertRaises(ValueError):
                experiment.train(group)

    def test_disjoint_objects_and_visible_cells(self):
        for seed in (*experiment.CALIBRATION, *experiment.EXAM):
            lessons = list(experiment.scenes(seed, 'stable', False))
            probes = list(experiment.scenes(seed, 'stable', True))
            self.assertEqual(len({case[:2] for case in lessons+probes}), 32)
            self.assertFalse(set(c[1] for c in lessons).intersection(c[1] for c in probes))
            self.assertEqual([gd.pair(c[2]) for c in probes], list(gd.PAIRS))
            for n, expected in zip(experiment.STEPS, [[0, 1, 1, 2], [1, 2, 4, 5], [2, 4, 8, 10]]):
                self.assertEqual(sorted(sum(w in c[2].split() for c in lessons[:n]) for w in gd.WORDS),
                                 expected)

    def test_real_calls_contact_and_replay_order(self):
        actual = experiment.fz.apply_one
        restart = experiment.restart
        calls, stages = [], []

        def observed(host, case, role, action, exam):
            result = actual(host, case, role, action, exam)
            calls.append((exam, result[3]))
            return result

        def relaunch(jobs):
            stages.append((len(calls), len(jobs), len(jobs[0][0])))
            return restart(jobs)

        with patch.object(experiment.fz, 'apply_one', observed), patch.object(experiment, 'restart', relaunch):
            report = experiment.run([13153], [13025])
        self.assertEqual(stages, [(112, 6, 8), (112, 6, 1)])
        self.assertEqual(calls[112:], [(True, 2)]*(2*3*8*8))
        self.assertEqual(sum(price for _, price in calls), report['calibration_contacts']+96+768)
        for _, _, _, totals, _, _, groups in report['rows']:
            self.assertEqual(sum(g[0] for g in groups), 8)
            for i, values in enumerate(totals):
                self.assertEqual(sum(values[:3]), 40)
                self.assertEqual(values[0], sum(g[i+1] for g in groups))
                self.assertEqual(values[3], 16)

    def test_incomplete_contact_aborts_before_feedback(self):
        host = experiment.setup()[0]
        with patch.object(experiment.fz, 'apply_one', return_value=(1, 2, 2, 1)):
            with self.assertRaisesRegex(ArithmeticError, 'missing contacts'):
                experiment.paid(host, 13026, 'stable')
