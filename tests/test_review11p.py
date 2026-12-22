import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from trial_return11p import process
from vibeweights.return11p import Confirmed, Familiarity, Patient


def observations(value):
    return [{None: value, **{i: int((i % 3 == 0) != value) for i in range(10)}} for _ in range(2)]


class RevisitTests(unittest.TestCase):
    def test_return_needs_confirmation(self):
        for cls, at in [(Familiarity, 36), (Confirmed, 48)]:
            obj = cls()
            hits = []
            for t, bit in enumerate([0]*12+[1]*12+[0]*24):
                if obj.observe(observations(bit), [None, None]):
                    hits.append(t+1)
            self.assertEqual(hits, [at])

    def test_selector_replay_with_pending_context(self):
        data = [(observations((i//12) % 2), (1, 0)) for i in range(110)]
        for mode in ('context', 'patient', 'adaptive', 'random', 'full', 'sparse'):
            args = data, [None, 0], [1, 2], mode, 11, 'history'
            a = process(*args, True)
            self.assertEqual(a, process(*args, False))
            if mode != 'full':
                self.assertEqual(sum(r[-1] for r in a[0]), 12*len(data))

    def test_no_access_to_future_answers(self):
        fixed = [(observations(0), (0, 0))]*30
        for mode in ('adaptive', 'patient', 'random', 'context'):
            variants = [process(fixed+[(observations(1), (answer, answer))],
                                [None, 0], [1, 2], mode, 11, 'history', True)[0] for answer in (0, 1)]
            self.assertEqual(variants[0][-1][0], variants[1][-1][0])

    def test_longer_evidence_threshold_survives_reload(self):
        c = Patient([None, 1], [1, 2])
        self.assertEqual(type(c.restore(c.state())), Patient)
        self.assertEqual(c.min_samples, 6)
