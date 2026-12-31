from dataclasses import replace
from fractions import Fraction
from unittest import TestCase

from scripts import displacement11jf as ft, reliability11jf as hy
from vibeweights import budget11jf as jf


class Settlement(TestCase):
    def test_foreign_duplicate_or_skipped_resolution(self):
        a, b = jf.Channel('recent'), jf.Channel('recent')
        ta, tb = [x.commit(0, True, True, copy=False) for x in (a, b)]
        for t in (tb, replace(ta), None):
            with self.assertRaises(ValueError):
                a.resolve(t, True)
        with self.assertRaises(ValueError):
            a.commit(1, True, True, copy=False)
        with self.assertRaises(ValueError):
            a.resolve(ta, 1)
        a.resolve(ta, True)
        with self.assertRaises(ValueError):
            a.resolve(ta, True)
        for index in (True, 0, 2):
            with self.assertRaises(ValueError):
                a.commit(index, True, True, copy=False)

    def test_late_validity_never_rewrites_verdict(self):
        decisions = []
        for hit in (True, False):
            a = jf.Channel('recent')
            first = a.commit(0, False, False, copy=False)
            a.resolve(first, hit)
            second = a.commit(1, True, True, copy=False)
            self.assertEqual((first.probability, first.accept), (Fraction(1, 2), False))
            decisions.append(second.accept)
        self.assertEqual(decisions, [False, True])

    def test_copies_count_once(self):
        c = jf.Channel('recent')
        with self.assertRaises(ValueError):
            c.commit(0, True, False, copy=True)
        for i in range(3):
            t = c.commit(i, False, False, copy=True)
            self.assertEqual(t.probability, Fraction(i+1, i+2))
            c.resolve(t, False)

    def test_strict_gate_and_independence_assumption(self):
        # 2/3 observed successes become 3/5 with smoothing. No tie purchase.
        for rule, accepted in (('recent', False), ('naive', True)):
            c = jf.Channel(rule)
            for i in range(3):
                c.resolve(c.commit(i, True, True, copy=True), i != 2)
            v = c.commit(3, True, True, copy=True)
            self.assertEqual(v.accept, accepted)
            self.assertEqual(v.probability, Fraction(9, 13) if accepted else Fraction(3, 5))

    def test_disagreements_advance_clock_without_training_conditional_probability(self):
        for rule in ('recent', 'all'):
            c = jf.Channel(rule)
            c.resolve(c.commit(0, True, True, copy=False), True)
            for i in range(1, 9):
                t = c.commit(i, True, False, copy=False)
                self.assertFalse(t.accept)
                c.resolve(t, True)
            self.assertEqual(c.commit(9, True, True, copy=False).accept, rule == 'all')

    def test_schedule(self):
        for j in (0, 15, 16, 31):
            a, b, down, up, copied = [hy.faults(27320+j, 'a', 'b', level, j) for level in hy.LEVELS]
            self.assertEqual((down, up), (a, b) if j < 16 else (b, a))
            self.assertEqual(copied, [down[0], down[0], down[2]])

    def test_live_cold_start_and_budget(self):
        q = hy.q
        seed, family = 27308, q.lab.FAMILIES[0]
        channels = {level: {a: jf.Channel(a) for a in jf.CHECKED} for level in hy.LEVELS}
        row, scores = hy.trial(seed, family, 'missing', 0, q.ht.prepare(seed, family),
                               q.ht.lab.coefficients(), channels)
        for level, (_, entries) in zip(hy.LEVELS, row[-1], strict=True):
            self.assertEqual(entries[0][-1], entries[4][-1])
            self.assertEqual([len(x[1]) for x in entries], [3, 3, 3, 3, 0, 1, 1, 3, 3, 3])
            self.assertEqual(scores[level]['recent']['accepted'], 0)
            for x in entries[-3:]:
                self.assertEqual(len(set(n[0] for n in x[0])), 3)

    def test_exam_patterns_rejected(self):
        q = hy.q
        prep = q.ht.prepare(27308, q.lab.FAMILIES[0])
        data = prep[0]
        pools, _ = q.reserve(27308, prep)
        w = hy.W[0]
        changed = (*data[:-1], (*data[-1], (w, pools[w][0])))
        with self.assertRaises(ValueError):
            q.reserve(27308, (changed, *prep[1:]))


class RandomizedPath(TestCase):
    def setUp(self):
        self.rows = tuple(jf.Outcome(100, i, 2, i != 2, i == 0, x, y)
                          for i, (x, y) in enumerate([(10, 5), (15, 9), (159, 159)]))

    def test_unavailable_arm_and_irrelevant_no_op(self):
        p = jf.prices(self.rows, (100,))
        self.assertEqual(p, {0: (-5, -4), 2: (-5, -4), 3: (0, 0)})
        for bad in (self.rows[:2], self.rows[::-1], self.rows+self.rows[:1]):
            with self.assertRaises(ValueError):
                jf.prices(bad, (100,))
        for changes in (dict(early=161), dict(held=1), dict(cap=True)):
            with self.assertRaises(ValueError):
                replace(self.rows[0], **changes)

    def test_late_gain_does_not_cover_early_loss(self):
        p = jf.prices((replace(self.rows[0], late=12), *self.rows[1:]), (100,))
        self.assertTrue(ft.choice('late', 2, p, False))
        self.assertFalse(ft.choice('price', 2, p, True))

    def test_hidden_and_missing_outcomes(self):
        a = jf.Report((True, False)*4, (5, 0)*4)
        self.assertEqual(jf.observed((a,)*4), 80)
        with self.assertRaises(ValueError):
            jf.observed((a,)*3)
        with self.assertRaises(ValueError):
            replace(a, counts=(5,)*8)

    def test_precommitted_slots_and_no_double_payment(self):
        rates = tuple(jf.gy.Rates(str(i), ((1, 10-i), (2, 1))) for i in range(4))
        for hold, expected in ((True, (0, -1, -1, -1)), (False, (0, 0, -1, -1))):
            slots, changed = jf.allocate(rates, 2, hold)
            self.assertTrue(changed)
            self.assertEqual(slots, expected)
            ledger = jf.gy.Budget(rates, 2, slots)
            ledger.redeem('0', ledger.grants[0])
            with self.assertRaises(ValueError):
                ledger.redeem('0', ledger.grants[0])
            with self.assertRaises(ValueError):
                ledger.close()
        with self.assertRaises(ValueError):
            jf.allocate(rates[:-1], 2, True)

    def test_live_donor_protection_and_no_hidden_training(self):
        course = ft.Course()
        trace, scores, rows = course.classroom(100, 'train', None)
        self.assertEqual(len(rows), 3)
        for c in scores.values():
            self.assertEqual(c['paid']+c['unspent'], c['cap'])
        for pair, (cap, coin, batch) in enumerate(trace):
            early, late = batch[0]
            self.assertEqual(rows[pair].early, sum(r[3] for r in early))
            self.assertEqual(rows[pair].late, sum(r[3] for r in late))
            self.assertEqual(rows[pair].held, bool(coin))
            self.assertEqual(rows[pair].cap, cap)
        before = jf.prices(tuple(rows), (100,))
        execute = course.apply

        def hide(*args):
            feedback, raw = execute(*args)
            args[2]['right'] += 10
            return feedback, (raw[0], '55555555')

        course.apply = hide
        changed, counters, rows = course.classroom(100, 'train', None)
        self.assertNotEqual(trace, changed)
        self.assertNotEqual(counters, scores)
        self.assertEqual(jf.prices(tuple(rows), (100,)), before)

    def test_start_exclusions(self):
        self.assertEqual(ft.start(0)[0], (12000, 68000))
        self.assertEqual(ft.start(87)[-1][1]+5, 70111)
        for i in (True, -1, 88, 104):
            with self.assertRaises(ValueError):
                ft.start(i)
        for g in (True, -2, 20):
            with self.assertRaises(ValueError):
                hy.block(g, None)
