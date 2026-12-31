"""Small causal, adversarial and restart probes on development starts only."""
import unittest
from unittest.mock import patch

import joint11iv as lab
from vibeweights import joint11iv as iv
from vibeweights.fused11gm import Head

WORDS = lab.WORDS
NEED, COUNTS = (12, 16, 20, 24), (6, 8, 10, 14)


def model(first, second):
    return Head.build({w: tuple(1 if str(i) in hits else -1 for hits in (first, second))
                       for i, w in enumerate(WORDS)})


LESSONS = tuple((w, x, 1) for w in WORDS for x in ((1, 0), (0, 1)))


class Joint(unittest.TestCase):
    def test_solved_orders_with_overlapping_credit(self):
        own, paid = model('', ''), model('0123', '012')
        result = iv.measure(WORDS, own, LESSONS, paid)
        self.assertEqual(result.solved, (5, 0))
        self.assertEqual(result.single, (2, 2, 2, 1))
        self.assertEqual(result.joint, (4, 4, 4, 3))
        self.assertEqual(result.local_peers, (0,)*4)
        reverse = iv.measure(WORDS, paid, LESSONS, own)
        self.assertEqual(reverse.joint, (0,)*4)
        self.assertEqual(reverse.local_peers, (-4, -4, -4, -3))

    def test_no_credit_for_a_failed_order(self):
        got = iv.measure(WORDS, model('', ''), LESSONS, model('01', '01'))
        self.assertEqual(got.single, (2, 2, 0, 0))
        self.assertEqual(got.joint, (0,)*4)
        self.assertEqual(got.solved, (0, 0))

    def test_no_mixed_or_repeated_round(self):
        m = model('012', '123')
        for bad in (LESSONS[:-1], LESSONS[::-1], LESSONS[:-1]+LESSONS[-2:-1],
                    LESSONS[:-1]+((WORDS[-1], (0, 1), True),)):
            with self.assertRaises(ValueError):
                iv.measure(WORDS, m, bad, m)

    def test_joint_update_price_and_negative_feedback(self):
        table = {(True, 'YX'): (6, 1), (False, 'X'): (3, 1)}
        best = ('-', '-', '-', 'YX')
        self.assertEqual(iv.choose(NEED, COUNTS, 150, table), best)
        self.assertEqual(iv.choose(NEED, COUNTS, 149, table), ('-', 'X', '-', '-'))
        self.assertEqual(iv.choose(NEED, COUNTS, 150, table, previous=(best, (0, 0, 0, -6))),
                         ('-', '-', 'YX', '-'))
        self.assertEqual(iv.choose(NEED, COUNTS, 0, table), ('-',)*4)
        self.assertEqual(iv.choose(NEED, COUNTS, 450, {}), ('-',)*4)

    def test_invalid_claims(self):
        for table in ({(False, 'X'): (7, 1)}, {(True, 'X'): (False, 1)}, {(False, '-'): (0, 2)}):
            with self.assertRaises(ValueError):
                iv.choose(NEED, COUNTS, 450, table)
        for previous in ((('-',)*4, (0, 0, 0, 1)), (('X',)*4, (7, 0, 0, 0)),
                         (('double',)*4, (0,)*4)):
            with self.assertRaises(ValueError):
                iv.choose(NEED, COUNTS, 450, {}, previous=previous)
        for seed in (lab.LEARNING.start, True, lab.TEST.stop):
            with self.assertRaises(ValueError):
                lab.run([lab.LEARNING.start], [seed])

    def test_transfer_single_and_joint_use_the_same_purchases(self):
        starts = range(33111, 33123)
        tables, records = lab.learn(starts)
        stats, observed = lab.hz.learn(starts)
        self.assertEqual({k: tuple(v) for k, v in stats.items()}, tables[1])
        self.assertEqual([r[:3]+r[-2:] for r in records], observed)
        self.assertEqual(sum(v[1] for v in tables[2].values()), 27)
        self.assertTrue(all(not key[0] for key in tables[4]))

    def test_switch_uses_only_paid_feedback_and_disjoint_exams(self):
        paid, events, exams = [], [], []
        teach, send, holdout = lab.hz.gh.paid, lab.hz.send, lab.hz.exams
        def observed(label, *args):
            lessons = teach(label, *args)
            paid.extend((w, x) for w, x, _ in lessons)
            events.append(label)
            return lessons
        def delivery(*args):
            events.append(len(paid))
            return send(*args)
        def tasks(*args):
            exams.extend(holdout(*args))
            return tuple(exams[-96:])
        with patch.object(lab.hz.gh, 'paid', observed), patch.object(lab.hz, 'send', delivery), \
                patch.object(lab.hz, 'exams', tasks):
            lab.trial(33111, 'switch', 6, ({},)*5)
        self.assertEqual(len(paid), 934)
        self.assertEqual(len(set(paid+exams)), 934+192)
        k = events.index(470)
        self.assertEqual(events[k:k+3], [470, 470, 'hz-33111-0-feedback'])

    def test_exam_has_no_influence(self):
        tables = ({(False, 'YX'): (1, 4), (True, 'X'): (2, 2)},)*5
        row, heads, exam, goal = lab.trial(33117, 'switch', 6, tables)
        altered = tuple((w, tuple(-k for k in x)) for w, x in exam)
        with patch.object(lab.hz, 'exams', return_value=altered):
            repeated = lab.trial(33117, 'switch', 6, tables)
        self.assertEqual((row, heads), repeated[:2])
        self.assertNotEqual(goal, repeated[-1])

    def test_rebuild_detects_missing_lesson(self):
        scenes = lab.hz.scenes(33111)
        initial = next(scenes)
        feedback = initial[3]()
        now = next(scenes)
        plan = ('XY', 'YX', 'X', 'Y')
        before = lab.hz.send(now[0], plan, 6)
        with self.assertRaisesRegex(ArithmeticError, 'lost lesson'):
            list(lab.revoke(33111, initial[0], feedback[:-1], now, plan, before))

    def test_retained_mix_matches_brute_force(self):
        from itertools import permutations, product
        table = {(False, 'XY'): (3, 1), (False, 'YX'): (6, 1),
                 (True, 'Y'): (6, 1), (True, 'YX'): (3, 1)}
        first = (('Y', 'XY', 'YX', 'Y'), (0, 3, -3, 0))
        choices = set()
        for a, b in product(('XY', 'YX'), repeat=2):
            for plan in permutations(('Y', 'Y', a, b)):
                value = 0
                for i, action in enumerate(plan):
                    points = table.get((i >= 2, action), (0, 1))[0]*200//3
                    if first[0][i] == action:
                        points += first[1][i]*250//3
                    value += NEED[i]*points
                choices.add((value, plan))
        actual = iv.choose(NEED, COUNTS, 450, table, previous=first, retain_mix=True)
        self.assertEqual(actual, max(choices)[1])
        for cost, previous in ((449, first), (450, None)):
            with self.assertRaises(ValueError):
                iv.choose(NEED, COUNTS, cost, table, previous=previous, retain_mix=True)

    def test_relative_changes_only_the_planning_counts(self):
        table = {(False, 'XY'): (3, 1), (True, 'Y'): (6, 1)}
        first = lab.trial(33215, 'switch', 6, ({}, {}, table, table, table))
        later = lab.trial(33215, 'relative', 6, ({}, {}, table, table, table))
        self.assertEqual(first[0][5:7], later[0][5:7])
        self.assertEqual(first[1][18], later[1][22])
        self.assertEqual(first[1][:16], later[1][:16])
        self.assertEqual(first[2:], later[2:])
        self.assertEqual(later[0][8][24], later[0][6][2][0])
        self.assertCountEqual(later[0][7][24].replace('4', '3'),
                              later[0][6][1][0].replace('4', '3'))

    def test_restart_and_all_limits(self):
        with patch.object(lab, 'LEARNING', range(33111, 33119)), \
                patch.object(lab, 'TEST', range(33200, 33712)):
            report = lab.run(lab.LEARNING, [33200, 33328, 33456, 33584])
        self.assertEqual(set(report['summary']), {'main6', 'limits3', 'limits8', 'switch6', 'repeat6'})
        for row in report['rows']:
            full = len(row[7])-1
            self.assertEqual(row[8][full], 1800)
            self.assertTrue(all(v <= row[2]*75 for i, v in enumerate(row[8]) if i != full))
            self.assertEqual(len(set(row[8][16:19])), 1)
        switch = report['rows'][3]
        self.assertEqual(switch[7][20], switch[6][1][0])
        self.assertCountEqual(switch[10], 'ABCDXY')
        self.assertEqual(switch[8][-1], 0)
        self.assertEqual(switch[-1][-1], switch[-1][0])


if __name__ == '__main__':
    unittest.main()
