"""Small hand-scored cases and a full synthetic school for the spectral verifier."""
import json
from pathlib import Path
import runpy
import unittest

import numpy as np


REF = runpy.run_path(str(Path(__file__).with_name('reference.py')))
predict, batch = REF['predict'], REF['batch']


def synthetic(f=0, width=2048):
    rng = np.random.default_rng(42+f)
    return (rng.integers(0, 40, (6, 44, width), dtype=np.int64),
            rng.integers(0, 40, (6, 10, width), dtype=np.int64))


class ReferenceTests(unittest.TestCase):
    def test_exact_boundaries(self):
        for u, v, group in [(0, 0, 0), (0, 1, 2), (3, 5, 1), (3, 6, 1), (3, 7, 2), (7, 7, 0)]:
            self.assertEqual(REF['bucket'](u, v), group)
            self.assertEqual(REF['bucket'](v, u), -group)

    def test_pair_gap_not_runner_up_and_joint_priority(self):
        choices, pending = predict([5, 4, 0], [1, 3, 0], [0, 5, 6], [])
        self.assertEqual(pending, [('keep', 1, 0, 1), ('take', 1, 0, 2)])
        self.assertEqual(choices['keepLearn'], 1)
        self.assertEqual(choices['takeLearn'], 2)
        self.assertEqual(choices['joint'], 2)
        self.assertEqual(choices['takeGlobal'], 0)
        self.assertEqual(choices['mean'], 1)

    def test_tied_winners_and_third_class_mean(self):
        choices, pending = predict([5, 0, 4], [0, 5, 4], [3, 3, 3], [])
        self.assertEqual(pending, [('keep', 0, 0, 1)])
        self.assertEqual(choices['mean'], 2)
        self.assertEqual(choices['joint'], 0)
        self.assertEqual(choices['latest'], 0)

    def test_price_and_history_separation(self):
        history = [('keep', 1, True)]*2 + [('keep', 1, False), ('take', 1, False)]
        choices, _ = predict([1, 0], [0, 2], [0, 2], history)
        self.assertEqual(choices['keepLearn'], 1)
        self.assertEqual(choices['keepSafe'], 0)
        self.assertEqual(choices['takeLearn'], 0)
        self.assertEqual(choices['joint'], 1)
        self.assertEqual(choices['keepGlobal'], 1)
        self.assertEqual(choices['takeGlobal'], 0)

    def test_local_balance_and_tie_break(self):
        history = [('take', -1, True)]*3 + [('take', 1, False)]
        self.assertEqual(predict([1, 0], [1, 0], [0, 2], history)[0]['takeLearn'], 0)
        history.append(('take', -1, True))
        self.assertEqual(predict([1, 0], [1, 0], [0, 2], history)[0]['takeLearn'], 1)

    def test_no_same_batch_feedback_and_wrong_to_wrong_counts(self):
        # Identical queries for three labels. First an injury, then a repair, then both wrong.
        own = np.array([[1], [0], [0]])
        start = np.array([[0], [2], [0]])
        history = []
        heads, data = (own, start, own), np.ones((3, 1, 1), dtype=np.int64)
        counts, updates = batch(heads, data, history)
        self.assertEqual(history, [])
        self.assertEqual(updates, [('keep', 1, False), ('keep', 1, True)])
        self.assertEqual(counts['keepSafe'], [1, 1, 1, 0, 0, 3])
        self.assertEqual(counts['keepGlobal'], [1, 0, 0, 1, 1, 0])
        self.assertEqual(batch(heads, data, updates)[0]['keepSafe'], counts['own'])

    def test_strict_archive(self):
        report = dict(published=0, rows=[dict(arms=dict(own=dict(fixed=[1])))])
        raw = json.dumps(report, sort_keys=True, separators=(',', ':')).encode()+b'\n'
        REF['verify'](raw, report)
        for bad in (raw[:-1], raw.replace(b'[1]', b'[0]'), raw.replace(b'[1]', b'[true]'),
                    raw.replace(b'[1]', b'[1.0]'), raw.replace(b'"published":0,', b'')):
            with self.assertRaises(ValueError):
                REF['verify'](bad, report)

    def test_spectral_school_and_exam_isolation(self):
        lj = runpy.run_path(str(REF['PEER']/'check_lj.py'))
        native, other = synthetic(width=16)
        prior = lj['school'](0, native, other)
        rows = REF['school'](lj, 0, native, other, prior)
        self.assertEqual(len(rows), 33)
        for row in rows:
            self.assertEqual(len(row['arms']), 13)
            for record in row['arms'].values():
                self.assertEqual(record['later'] is None, row['t'] == 10)
        native[:, 36:] = np.roll(native[:, 36:], 1, axis=0)
        changed = lj['school'](0, native, other)
        rerun = REF['school'](lj, 0, native, other, changed)
        self.assertNotEqual(rows, rerun)
        for old, new in zip(rows, rerun, strict=True):
            for name in old['arms']:
                self.assertEqual(old['arms'][name]['later'], new['arms'][name]['later'])
        changed[0]['latest']['head'] = 'wrong'
        with self.assertRaisesRegex(ValueError, '0/all/0/latest'):
            REF['school'](lj, 0, native, other, changed)


if __name__ == '__main__':
    unittest.main()
