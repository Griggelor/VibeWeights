from unittest import TestCase
from unittest.mock import patch

from scripts import adapt11gn as lab
from vibeweights import adapt11gn as gn


class Adaptation(TestCase):
    def test_ridge_update_for_an_exact_rank_one_example(self):
        history = tuple((w, 'geprueft', 2) for w in lab.WORDS*6)
        probe = tuple((w, 'geprueft', 3) for w in lab.WORDS*2)
        block = gn.update(history, probe, [0]*12)
        self.assertEqual(block, (((0, 0, 6, 0, 0, 0), 4000000),)*8)
        prior = gn.Fit()
        self.assertEqual(prior.plus(block).coefficients(), (0, 0, round(8*6*4000000/(8*36+24)), 0, 0, 0))
        self.assertEqual(prior.coefficients(), (0,)*6)
        for bad in ((history, probe[:-1]), (history[:-1], probe), (list(history), probe)):
            with self.assertRaises(ValueError):
                gn.update(*bad, [0]*12)
        for invalid in (block[:-1], (((0,)*6, True),)*8, (((7,)*6, 4),)*8,
                        (((1,), 0),), (((0,), 0),)*8, (([0]*6, 0),)*8, ([(0,)*6, 0],)*8,
                        (((False,)*6, 0),)*8, (((0,)*5+([],), 0),)*8):
            with self.assertRaises(ValueError):
                prior.plus(invalid)

    def test_late_feedback_is_invisible_to_current_choices_and_expires_after_four(self):
        copies = lab.gg.hosts()
        head = lab.gk.reference()
        normal = lab.observed
        paid = []

        def changed(school, seed, regime, indices):
            rows = normal(school, seed, regime, indices)
            paid.append(len(rows))
            if seed == 15249 and len(rows) == 8:
                return tuple((w, a, 5-r) for w, a, r in rows)
            return rows

        original = lab.prepare(copies, 0, 'switch', head)
        with patch.object(lab, 'observed', changed):
            other = lab.prepare(copies, 0, 'switch', head)
            self.assertEqual(next(original), next(other))
            self.assertEqual(paid, [24, 24])
        # Advance only the altered generator under the injection.
        for stage in range(1, 7):
            first = next(original)
            with patch.object(lab, 'observed', changed):
                second = next(other)
            self.assertNotEqual(first[-1], second[-1])
            if stage <= 4:
                self.assertNotEqual(first[1][-1], second[1][-1])
            else:
                self.assertEqual(first[1][-1], second[1][-1])
                self.assertEqual(first[0][0][-1], second[0][0][-1])

    def test_real_sequence_restarts_at_each_series_and_changes_regime(self):
        self.assertEqual(lab.distribution(0, 7, 'switch'), ('old', 35))
        self.assertEqual(lab.distribution(1, 8, 'switch'), ('old', 35))
        self.assertEqual(lab.distribution(0, 8, 'switch'), ('wide', 80))
        report = lab.run([0])
        self.assertEqual(len(report['rows']), 48)
        narrow, wide, changed = [report['rows'][i:i+16] for i in (0, 16, 32)]
        for group in (narrow, wide, changed):
            self.assertEqual(group[0][2], (0,)*6)
            self.assertEqual(group[0][3][3], group[0][3][5])
        for i in range(16):
            if i < 8:
                self.assertEqual(changed[i][2:], narrow[i][2:])
            if i >= 12:
                self.assertEqual(changed[i][2], wide[i][2])
                self.assertEqual(changed[i][3][-1], wide[i][3][-1])
