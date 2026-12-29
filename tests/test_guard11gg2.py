"""Independent checks for visible outcomes, paid choices and host separation."""
from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from scripts import partial11gg2 as study
from vibeweights import partial11gg2 as gg


class PartialCounts(TestCase):
    def test_histogram_rejects_bad_counts_before_any_prediction(self):
        clean = [0]*6
        for invalid in ([-1, 1, 0, 0, 0, 0], [1.0]+clean[1:], [True]+clean[1:], clean[:-1], clean+[0]):
            with self.subTest(row=invalid), self.assertRaises(ValueError):
                gg.estimate([1000000]*12, (invalid, invalid))

    def test_unknown_distribution_does_not_become_a_valid_counterfactual(self):
        with self.assertRaises(ValueError):
            study.scene(14737, 'betrieb', 0, 0, 'misspelled')

    def test_hidden_events_and_mask_are_not_interchangeable(self):
        seed = 14737
        host = study.hosts()[1]
        case = study.scene(seed, 'wartung', 0, 0, 'both', True)
        role = study.roles(seed)[case.anchor]
        mask = ((False, True, False, True, False), (True,)*5)
        for chosen in (0, 1):
            honest = replace(case, hot=0, truth=(True, True), sizes=(5, 2), visibility=mask)
            self.assertEqual(study.apply(host, role, honest, gg.ACTIONS[chosen], True),
                             ((5, 2), (2, 2))[chosen])
        with self.assertRaises(ValueError):
            broken = replace(case, visibility=((2,)*5, (False,)*5))
            study.apply(host, role, broken, gg.ACTIONS[0], True)

    def test_calibration_host_must_be_checked_before_replacement(self):
        copies = study.hosts()
        test = study.hosts()
        fit = gg.fit

        def inject(samples):
            result = fit(samples)
            copies[0] = copies[1]
            return result

        with patch.object(study, 'hosts', side_effect=[copies, test]), patch.object(gg, 'fit', inject):
            with self.assertRaisesRegex(ArithmeticError, 'FH|host'):
                study.run([14737], [14545])

    def test_only_visible_counts_enter_the_real_learner(self):
        seed = 14545
        copies = study.hosts()
        samples = list(study.samples(copies, [seed]))
        self.assertEqual(len(samples), 4*8*3)
        seen = 0
        for w, world in enumerate(study.WORLDS):
            for i, word in enumerate(study.WORDS*2):
                block = samples[w*24+i*3:w*24+i*3+3]
                self.assertEqual([len(x) for x, _ in block], [8, 16, 24])
                self.assertEqual(len({t for _, t in block}), 1)
                name, action, reward = block[0][1]
                self.assertEqual(name, word)
                j = gg.ACTIONS.index(action)
                case = study.probes(seed, world)[i]
                count = case.sizes[j] if case.truth[j] else 0
                expected = sum(case.visibility[j][:count])
                seen += int(expected < count)
                self.assertEqual(reward, expected)
        self.assertGreater(seen, 0)
