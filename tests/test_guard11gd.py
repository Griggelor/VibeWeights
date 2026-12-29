"""Independent checks for paid FT observations and held-out GD choices."""
from fractions import Fraction
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from scripts import local11gd as lab

from vibeweights import local11gd as gd


CHECK, RELEASE = 'geprueft', 'freigegeben'


class LocalEvidence(TestCase):
    def test_same_signed_weight_different_information(self):
        one = (('wartung heute', CHECK, 1),)
        repeated = one + (('wartung morgen', RELEASE, 0),)
        replaced = (('wartung heute', CHECK, 3), ('wartung morgen', RELEASE, 1),
                    ('wartung morgen', RELEASE, 1))
        opposite = one + (('wartung heute', CHECK, 0), ('wartung heute', RELEASE, 0))
        a, b, c, d = [gd.describe(rows, 'heute wartung')
                      for rows in (one, repeated, replaced, opposite)]
        self.assertEqual(a[0][:3], b[0][:3])
        self.assertNotEqual(a[0][:5], b[0][:5])
        self.assertEqual(c[0][:5], d[0][:5])
        self.assertNotEqual(c[0], d[0])
        self.assertGreater(c[1]['vote'], 0)
        self.assertLess(d[1]['vote'], 0)
        self.assertEqual([x[2] for x in (a, b, c, d)], [(1, 1), (2, 1), (3, 1), (3, 3)])

    def test_unobserved_pair_and_observed_silence_are_distinct(self):
        # Exhaust the small space of valid returns, with asymmetric action counts.
        for first, second, third in product((0, 1, 3), repeat=3):
            rows = (('wartung heute', CHECK, first), ('wartung heute', CHECK, second),
                    ('wartung heute', RELEASE, third), ('betrieb morgen', RELEASE, 3))
            gap = Fraction(first+second, 2) - third
            prior = round(gap*1_000_000)
            _, old, counts = gd.describe(rows, 'morgen wartung')
            self.assertEqual((counts, old['table'], old['activity'], old['blend']),
                             ((3, 0), prior, prior, prior))
            self.assertEqual(old['word'], first+second-third-3)
            extra = (('wartung morgen', CHECK, 0),)
            _, new, counts = gd.describe(rows+extra, 'wartung morgen')
            self.assertEqual((counts, new['table']), ((4, 1), 0))
            pooled = Fraction(first+second, 3) - third
            self.assertEqual(new['blend'], round(pooled*2_000_000/3))
            self.assertEqual(gd.describe((rows+extra)[::-1], 'morgen wartung'),
                             gd.describe(rows+extra, 'wartung morgen'))

    def test_silence_trains_utility_but_never_supplies_a_direction(self):
        # A rank-one regression with x=(1,1,1/2), ridge 8, ||x||²=9/4.
        history = (('wartung heute', CHECK, 1),)
        informative = history, ('wartung morgen', CHECK, 3)
        silent = history, ('wartung morgen', CHECK, 0)
        expected = [97561, 97561, 48780]
        self.assertEqual(gd.fit([informative, silent])['weight'], [[0, 0, 0], expected])
        self.assertEqual(gd.fit([informative])['weight'], [[292683, 292683, 146341], expected])
        with self.assertRaises(ValueError):
            gd.fit([silent])


class PaidCalibration(TestCase):
    def test_same_actual_lessons_and_same_informative_trials_for_each_head(self):
        observations, prepared, histories, training = [], [], [], []
        apply, restart, prepare, fit = lab.fz.apply_one, lab.restart, lab.prepare, gd.fit

        def observe(host, case, role, action, exam):
            result = apply(host, case, role, action, exam)
            _, _, hint, hot, truth = case
            index = (CHECK, RELEASE).index(action)
            reward = int(truth[index]) * (3 if hot == index else 1)
            self.assertEqual((result[0], result[3]), (reward, 2))
            observations.append((case, (hint, action, reward), exam))
            return result

        def train(samples):
            training.extend(samples)
            return fit(training)

        def record(history, model):
            histories.append(history)
            return prepare(history, model)

        def run(jobs):
            # Neither calibration nor exam labels travel to the separate process.
            self.assertEqual(len(observations), 2*(24+8)+2*24)
            plans, digest = restart(jobs)
            if not prepared:
                prepared.extend(plans)
            return plans, digest

        with patch.object(lab.fz, 'apply_one', observe), patch.object(lab, 'restart', run), \
                patch.object(lab, 'prepare', record), patch.object(gd, 'fit', train):
            data = lab.run([13153], [13025])

        self.assertEqual(data['calibration_contacts'], 128)
        self.assertEqual(len(observations), 112+6*8*8)
        lessons = [row for _, row, _ in observations]
        self.assertEqual(training, [(tuple(lessons[k:k+n]), target) for k in (0, 32)
                                   for n in (4, 12, 24) for target in lessons[k+24:k+32]])
        self.assertEqual(histories, [tuple(lessons[k:k+n]) for k in (64, 88)
                                    for n in (4, 12, 24)])
        taught = {case[1] for case, _, _ in observations[64:112]}
        self.assertTrue(taught.isdisjoint(case[1] for case, _, _ in observations[112:]))
        self.assertEqual(len(data['rows']), 6)
        for i, (row, plans) in enumerate(zip(data['rows'], prepared, strict=True)):
            # Score against the hidden simulator only after applying all heads.
            section = observations[112+64*i:112+64*(i+1)]
            probes = [case for case, _, _ in section[:8]]
            self.assertEqual(len({case[2] for case in probes}), 8)
            for k in range(8):
                self.assertEqual([case for case, _, _ in section[8*k:8*k+8]], probes)
            informative = [j for j, (_, _, _, _, truth) in enumerate(probes)
                           if truth[plans[-1][j][0]]]
            self.assertEqual(row[4], len(informative))
            errors = [sum((plan[j][1] - (1_000_000 if probes[j][3] == 0 else 0))**2
                          for j in informative) for plan in plans[-3:]]
            self.assertEqual(row[5], errors)
