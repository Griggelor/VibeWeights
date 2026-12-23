import json
import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.course11ak import Pupil
    from vibeweights.specialist11ao import diagnose


@unittest.skipIf(np is None, 'optional NumPy')
class SpecialistTests(unittest.TestCase):
    def test_is_reversible_and_test_labels_do_not_choose(self):
        rng = np.random.default_rng(42)
        pupil = Pupil('private', 7)
        def bank():
            return [(rng.normal(size=(8, 512)), rng.integers(0, 6, 8)) for _ in range(3)]
        known, monitor, feedback, test = bank(), bank(), bank(), bank()
        original = pupil.save()
        copies = [[(x.copy(), y.copy()) for x, y in b]
                  for b in (known, monitor, feedback, test)]
        first = diagnose(pupil, known, monitor, feedback, test, 1)
        second = diagnose(pupil, known, monitor, feedback,
                          [(x, (y + 1) % 6) for x, y in test], 1)
        for field in ('monitor', 'expansion_accepted', 'dream_accepted', 'corrections'):
            self.assertEqual(first[field], second[field])
        self.assertEqual(original, pupil.save())
        self.assertTrue(first['rollback_exact'])
        self.assertEqual(first['costs']['dream_steps'], 144)
        self.assertEqual(first['dream_counterfactual'], not first['expansion_accepted'])
        for bank0, copy in zip((known, monitor, feedback, test), copies):
            for (x, y), (cx, cy) in zip(bank0, copy):
                np.testing.assert_array_equal(x, cx)
                np.testing.assert_array_equal(y, cy)
        for t in first['test']['transitions']:
            self.assertLessEqual(t['dream_retained_new'], t['special_gained'])
            self.assertLessEqual(t['rare_special_lost'], t['rare_old_correct'])
            self.assertLessEqual(t['rare_dream_lost'], t['dream_lost_old'])
        json.dumps(first, allow_nan=False)

    def test_invalid_bank(self):
        pupil = Pupil('private', 0)
        empty = [(np.empty((0, 512)), np.empty(0, dtype=int))] * 3
        with self.assertRaises(ValueError):
            diagnose(pupil, empty, empty, empty, empty, 0)

    def test_rejected_expansion_still_consolidates(self):
        rng = np.random.default_rng(13)
        pupil = Pupil('private', 3)
        known = [(rng.normal(size=(5, 512)), rng.integers(0, 6, 5)) for _ in range(3)]
        # Baseline is already perfect, so a strict-gain monitor gate must reject.
        monitor = []
        for c in range(3):
            x = rng.normal(size=(5, 512))
            monitor.append((x, pupil.scores(c, x).argmax(1)))
        result = diagnose(pupil, known, monitor, known, monitor, 5)
        self.assertFalse(result['expansion_accepted'])
        self.assertFalse(result['dream_accepted'])
        self.assertTrue(result['dream_counterfactual'])
        self.assertEqual(result['costs']['dream_steps'], 144)
