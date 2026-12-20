import json
from pathlib import Path
import unittest

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from diagnose_transfer03 import diagnose, paired_rows, softplus

FOLDER = Path(__file__).resolve().parents[1] / 'docs/evidence/transfer03'


class DiagnosisTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = diagnose(FOLDER)

    def test_pair_layout_and_decomposition(self):
        pairs = self.result['pairs']
        self.assertEqual(len(pairs), 8)
        self.assertEqual([p['family'] for p in pairs], ['kite'] * 4 + ['chest'] * 4)
        self.assertEqual(pairs[0]['worlds'][0]['key'], 'Lasu-nalo')
        for p in pairs:
            for arm in ('ce', 'contrast'):
                for stage in ('initial', 'final'):
                    bias = p[arm][stage]['class_bias']
                    contrast = p[arm][stage]['world_contrast']
                    for w, reconstructed in zip(p['worlds'], (bias + contrast, bias - contrast)):
                        sign = 1 if w['expected'] == p['class_a'] else -1
                        self.assertAlmostEqual(sign * w[arm][stage], reconstructed)
        for arm in ('ce', 'contrast'):
            self.assertEqual(sum(p[arm]['final']['sum_positive'] for p in pairs), 8)
            self.assertEqual(sum(p[arm]['final']['both_positive'] for p in pairs), 2)

    def test_ce_cap_and_observed_practice(self):
        ce, contrast = (self.result['arms'][a] for a in ('ce', 'contrast'))
        self.assertAlmostEqual(ce['merged_minus_local_ce'], 0.03979754447937012)
        self.assertAlmostEqual(contrast['merged_minus_local_ce'], -0.0016722679138183594)
        for arm in (ce, contrast):
            self.assertLessEqual(arm['relative_change'], arm['relative_cap'])
            self.assertEqual(arm['practice']['kite']['pairs'], 0)
            self.assertFalse(arm['practice']['kite']['gate']['passed'])
        self.assertEqual(ce['practice']['kite']['singles'], 4)
        self.assertEqual(self.result['decision']['status'], 'STOP_PRACTICE')

    def test_reject_bad_pair(self):
        score = json.loads((FOLDER / 'practice-ce-score.json').read_text())
        del score['kite']['details']['Lasu-nalo']
        with self.assertRaises(ValueError):
            paired_rows(score)

    def test_stable_softplus(self):
        self.assertAlmostEqual(softplus(1000), 1000)
        self.assertAlmostEqual(softplus(-1000), 0)


if __name__ == '__main__':
    unittest.main()
