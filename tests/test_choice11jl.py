from dataclasses import replace
from fractions import Fraction
from unittest import TestCase
from unittest.mock import patch

from scripts import ask11jl as hy, reserve11jl as ft
from vibeweights import choice11jl as jl


class PaidQueries(TestCase):
    def test_exact_forecast_after_a_hit(self):
        c = jl.Channel('filter')
        t = c.plan(0)
        self.assertEqual(t.probability, Fraction(13, 20))
        d = c.decide(t, True, False, copy=False)
        self.assertEqual(d.lessons, (None,))
        c.resolve(d, True)
        # 8 good to 5 poor after a hit. Then 15/16 stay, 1/16 switch.
        self.assertEqual(c.plan(1).probability, Fraction(283, 416))
        self.assertEqual(t.probability, Fraction(13, 20))

    def test_order_and_foreign_receipts(self):
        a, b = jl.Channel('filter'), jl.Channel('filter')
        for index in (-1, 1, False):
            with self.assertRaises(ValueError):
                a.plan(index)
        t = a.plan(0)
        with self.assertRaises(ValueError):
            a.plan(0)
        for ticket in (b.plan(0), replace(t), None):
            with self.assertRaises(ValueError):
                a.decide(ticket, True, False, copy=False)
        for u, v in [(True, False), (None, None), (1, True)]:
            with self.assertRaises(ValueError):
                a.decide(t, u, v, copy=True)
        d = a.decide(t, True, True, copy=True)
        with self.assertRaises(ValueError):
            a.decide(t, True, True, copy=True)
        with self.assertRaises(ValueError):
            a.resolve(d, 1)
        with self.assertRaises(ValueError):
            a.resolve(replace(d), True)
        a.resolve(d, True)
        with self.assertRaises(ValueError):
            a.resolve(d, True)

    def test_exact_copy_is_only_one_vote(self):
        for copy, expected in [(False, (False,)), (True, (None,))]:
            c = jl.Channel('window')
            decision = c.decide(c.plan(0), False, False, copy=copy)
            self.assertEqual(decision.lessons, expected)
            c.resolve(decision, False)
            self.assertEqual(c.plan(1).probability, Fraction(2, 3))

    def test_absence_is_neither_a_miss_nor_a_hit(self):
        for truth in (True, False):
            c = jl.Channel('filter')
            d = c.decide(c.plan(0), None, False, copy=False)
            self.assertEqual(d.lessons, (False,))
            c.resolve(d, truth)
            self.assertEqual(c.plan(1).probability, Fraction(13, 20))
        c = jl.Channel('two')
        self.assertEqual(c.decide(c.plan(0), None, None, copy=False).lessons, (None, None))

    def test_boundary_and_switching(self):
        c = jl.Channel('all')
        for j in range(3):
            t = c.plan(j)
            self.assertTrue(t.repeat)
            c.resolve(c.decide(t, True, True, copy=False), True)
        self.assertEqual(t.probability, Fraction(3, 4))
        t = c.plan(3)
        self.assertFalse(t.repeat)
        self.assertEqual(c.decide(t, True, False, copy=False).lessons, (True, False))
        c = jl.Channel('window')
        for j in range(3):
            c.resolve(c.decide(c.plan(j), True, None, copy=False), j != 2)
        t = c.plan(3)
        self.assertEqual(t.probability, Fraction(3, 5))
        self.assertEqual(c.decide(t, True, None, copy=False).lessons, (None,))

    def test_window_expires_without_response(self):
        for mode, expected in [('all', Fraction(2, 3)), ('window', Fraction(1, 2))]:
            c = jl.Channel(mode)
            c.resolve(c.decide(c.plan(0), True, False, copy=False), True)
            for i in range(1, 9):
                c.resolve(c.decide(c.plan(i), None, None, copy=False), False)
            self.assertEqual(c.plan(9).probability, expected)

    def test_real_if_payment_and_absence(self):
        q = hy.q
        seed, family = 72000, q.lab.FAMILIES[0]
        channels = {level: {a: jl.Channel(a) for a in jl.CHECKED} for level in hy.LEVELS}
        prep = q.ht.prepare(seed, family)
        row, scores = hy.trial(seed, family, 'missing', 0, prep, q.ht.lab.coefficients(), channels)
        for level, (errors, entries) in zip(hy.LEVELS, row[-1], strict=True):
            self.assertEqual([len(e[1]) for e in entries], [3]*8+[1, 0])
            self.assertEqual(entries[5][-1], entries[-1][-1])
            self.assertEqual(entries[0][0][0], entries[0][0][1])
            self.assertNotEqual(entries[4][0][0], entries[4][0][1])
            self.assertEqual(scores[level]['filter']['observed'], int(errors[0] is not None))
        pools, _ = q.reserve(seed, prep)
        data, word = prep[0], hy.W[0]
        changed = (*data[:-1], (*data[-1], (word, pools[word][0])))
        with self.assertRaises(ValueError):
            q.reserve(seed, (changed, *prep[1:]))

    def test_known_payment_positions(self):
        for i in (0, 15, 16, 31):
            good, bad, down, up, copy, missing = [
                hy.faults(72000+i//4, 'x', 'y', level, i) for level in hy.LEVELS]
            self.assertEqual((down, up), (good, bad) if i < 16 else (bad, good))
            self.assertEqual(copy, [down[0], down[0], down[2]])
            self.assertTrue(all(v is None or v == e for e, v in zip(down, missing, strict=True)))


class PaidAuctions(TestCase):
    def setUp(self):
        self.x = (100, -50)+(0,)*10
        self.rows = tuple((self.x, jl.jf.Outcome(100, i, 2, i != 2, i == 0, a, b))
                          for i, (a, b) in enumerate([(10, 7), (15, 4), (0, 159)]))

    def test_separate_price_and_no_op(self):
        model = jl.learn(self.rows, (100,))
        self.assertEqual(jl.estimate(self.x, model[0]), (-5, 3))
        self.assertFalse(jl.purchase('learned', self.x, True, model, False))
        self.assertTrue(jl.purchase('late', self.x, True, model, False))
        for arm in ft.ARMS['test']:
            self.assertFalse(jl.purchase(arm, self.x, False, model, True))

    def test_missing_arm_and_ties_keep_gs(self):
        rows = tuple((x, replace(r, held=True)) for x, r in self.rows)
        for data in (rows, tuple((x, replace(r, early=10, late=10)) for x, r in self.rows)):
            model = jl.learn(data, (100,))
            self.assertEqual(jl.estimate(self.x, model[0]), (0, 0))
            self.assertFalse(jl.purchase('learned', self.x, True, model, True))

    def test_vector_and_order_validation(self):
        for bad in (self.rows[:2], self.rows[::-1], self.rows+self.rows[:1]):
            with self.assertRaises(ValueError):
                jl.learn(bad, (100,))
        for x in (self.x[1:], (100, -25)+(0,)*10, self.x[:-1]+(True,)):
            with self.assertRaises(ValueError):
                jl.learn(((x, self.rows[0][1]), *self.rows[1:]), (100,))
        with self.assertRaises(ValueError):
            jl.purchase('random', self.x, 1, None, True)

    def test_features_change_learned_effect(self):
        rows = tuple(((100, -50, 100*(i-1))+(0,)*9,
                      jl.jf.Outcome(g, i, 2, True, g == 100, i if g == 100 else 1, 10))
                     for g in (100, 101) for i in range(3))
        model = jl.learn(rows, (100, 101))
        self.assertEqual(model[1][2], (0, 0))
        self.assertEqual([jl.purchase('learned', x, True, model, False) for x, _ in rows[:3]],
                         [False, False, True])

    def test_disjoint_starts_and_wrong_split(self):
        self.assertEqual(ft.start(0)[0], (14000, 75000))
        self.assertEqual(ft.start(87)[-1][1]+5, 77111)
        for i in (True, -1, 88, 104):
            with self.assertRaises(ValueError):
                ft.start(i)
        for g in (True, -2, 16):
            with self.assertRaises(ValueError):
                hy.block(g, None)
        with patch.object(ft.hb, 'start') as start:
            with self.assertRaises(ValueError):
                ft.Course().classroom(0, 'test', None)
            start.assert_not_called()

    def test_paid_path_without_hidden_targets(self):
        course = ft.Course()
        trace, scores, rows = course.classroom(100, 'train', None)
        for c in scores.values():
            self.assertEqual(c['paid']+c['unspent'], c['cap'])
        for pair, (cap, coin, batch) in enumerate(trace):
            x, held, early, late = batch[0]
            self.assertEqual(held, coin)
            self.assertEqual(rows[pair][0], x)
            self.assertEqual(rows[pair][1].early, sum(r[3] for r in early))
            self.assertEqual(rows[pair][1].late, sum(r[3] for r in late))
            self.assertLessEqual(sum(r[1][2] for r in early), cap-held)
        apply = course.apply

        def altered(*args):
            feedback, raw = apply(*args)
            args[2]['right'] += 10
            return feedback, (raw[0], '55555555')

        course.apply = altered
        changed, counters, again = course.classroom(100, 'train', None)
        self.assertNotEqual(trace, changed)
        self.assertNotEqual(counters, scores)
        self.assertEqual(rows, again)
