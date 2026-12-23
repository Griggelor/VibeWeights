import json
import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.course11ak import Pupil
    from vibeweights.specialist11an import diagnose


@unittest.skipIf(np is None, 'optional NumPy')
class SpecialistTests(unittest.TestCase):
    def test_diagnostic_is_reversible_and_test_labels_do_not_choose(self):
        rng = np.random.default_rng(42)
        pupil = Pupil('private', 7)
        def bank():
            return [(rng.normal(size=(8, 512)), rng.integers(0, 6, 8)) for _ in range(3)]
        known, monitor, feedback, test = bank(), bank(), bank(), bank()
        saved = pupil.save()
        first = diagnose(pupil, known, monitor, feedback, test, 1)
        changed_test = [(x, (y + 1) % 6) for x, y in test]
        second = diagnose(pupil, known, monitor, feedback, changed_test, 1)
        assert first['expansion_accepted'] == second['expansion_accepted']
        assert first['dream_accepted'] == second['dream_accepted']
        assert first['monitor'] == second['monitor']
        assert first['rollback_exact'] and pupil.save() == saved
        assert first['costs']['specialist_steps'] == 96
        assert first['costs']['dream_steps'] in (0, 72)
        assert len(first['test']['transitions']) == 3
        json.dumps(first, allow_nan=False)


    def test_rejects_empty_data(self):
        pupil = Pupil('private', 0)
        empty = [(np.empty((0, 512)), np.empty(0, dtype=int))] * 3
        try:
            diagnose(pupil, empty, empty, empty, empty, 0)
        except ValueError:
            pass
        else:
            raise AssertionError('empty bank accepted')
