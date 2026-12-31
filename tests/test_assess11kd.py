"""Deployment and label isolation of the frozen assessor."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from scripts import assess11kd as lab


class AssessorRun(unittest.TestCase):
    def setUp(self):
        self.fit = lab.ARCHIVE/'kd_fit.json'
        self.model = lab.load(self.fit)
        rng = np.random.default_rng(42)
        self.x = rng.integers(1, 50, (4, 12, 12), dtype=np.int64)
        for i in range(len(self.x)):
            self.x[i, :, i] += 800
        self.banks = lab.study.teach(np.concatenate([self.x, self.x[:, ::-1]], axis=1))

    def test_exact_model_file_required(self):
        with TemporaryDirectory() as d:
            p = Path(d)/'different.json'
            with self.assertRaises(FileNotFoundError):
                lab.load(p)
            for raw in (b'{}', self.fit.read_bytes()[:-1], self.fit.read_bytes()+b' '):
                p.write_bytes(raw)
                with self.assertRaisesRegex(ValueError, 'unexpected KD'):
                    lab.load(p)

    def test_wrong_data_stops_before_exam(self):
        with patch.object(lab.study.data, 'schools', return_value=([], [], {})), \
                patch.object(lab.study.data, 'questions', side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError, 'unexpected study data'):
                lab.run('missing')

    def test_deployment_bypasses_jy_and_folds(self):
        local = lab.jy.Local.fit(self.x)
        expected = lab.choices(self.model, lab.jy.prepare(self.x), self.banks[0])
        with patch.object(lab.jy, 'estimate', side_effect=AssertionError), \
                patch.object(lab.jy, 'prepare', side_effect=AssertionError):
            for name, price in (('kd', 1), ('kd2', 2), ('kd4', 4)):
                actual = lab.decide(self.model, local, self.banks[0], price)
                for a, b in zip(actual, expected[name], strict=True):
                    np.testing.assert_array_equal(a, b)

    def test_missing_source_no_stale_result(self):
        for count in (0, 1, 3):
            with self.assertRaisesRegex(ValueError, 'requires two'):
                lab.phase(self.model, self.x, {'x': [None]*count}, self.x[:, 0], np.arange(4))

    def test_labels_and_oracle_are_for_scoring_only(self):
        heads = []
        def export(items, exam):
            heads.append(np.stack(items))
        with patch.object(lab.jo, 'isolated', side_effect=export):
            results = []
            for truth in (np.arange(4), np.arange(4)[::-1]):
                offers = {'x': [(b, truth) for b in self.banks]}
                phase = lab.phase(self.model, self.x, offers, self.x[:, 0], truth)
                case = phase['cases']['x']
                self.assertEqual(len(case['scores']), 14)
                self.assertEqual(case['none'], case['scores']['own'])
                results.append(case['scores'])
        np.testing.assert_array_equal(*heads)
        self.assertNotEqual(results[0]['oracle'][-1], results[1]['oracle'][-1])
        for key in results[0].keys()-{'oracle'}:
            self.assertEqual(results[0][key][-1], results[1][key][-1])
