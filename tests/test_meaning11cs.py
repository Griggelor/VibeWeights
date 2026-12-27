"""Instrument the probe, including identity, dead and rotated external paths."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import meaning11cs as probe


class Meaning(unittest.TestCase):
    def test_inventory_and_plan(self):
        plan = (ROOT / 'docs/PT11CS_PLAN.md').read_text(encoding='utf-8')
        seen = set()
        for topic, groups in probe.WORDS.items():
            for i, pole in enumerate(('−', '+')):
                self.assertIn(f'| {topic} | {pole} | {groups[i]} | {groups[i+2]} |', plan)
            for i, g in enumerate(groups):
                self.assertEqual(len(g.split()), 4 if i < 2 else 3)
                for w in g.split():
                    self.assertRegex(w, '^[a-z]+$')
                    self.assertNotIn(w, seen)
                    seen.add(w)
        self.assertEqual(len(seen), 56)

    def test_independent_synthetic_oracle(self):
        # Deliberately encode ideal semantics in a fake donor only. Independent
        # vocabulary assignment catches polarity changes and indexing mistakes.
        positives = (
            'warm boiling hot scorching heated sweltering torrid',
            'fast quick swift rapid speedy hasty brisk',
            'huge large giant big immense enormous massive',
            'deafening noisy loud booming thunderous raucous blaring',
        )
        negatives = (
            'cool cold freezing icy chilly frigid wintry',
            'slow leisurely gradual sluggish crawling plodding unhurried',
            'miniature little small tiny compact petite minuscule',
            'silent quiet soft faint hushed subdued muted',
        )
        vectors = {}
        for direction, by_topic in [(-1, negatives), (1, positives)]:
            for i, group in enumerate(by_topic):
                for w in group.split():
                    v = np.zeros(2048, np.float32)
                    v[i] = direction * len(w)
                    vectors[w] = v
        inputs, calls = [], []

        def embed(w):
            inputs.append(w)
            return vectors[w]

        def transform(x):
            self.assertEqual(x.dtype, np.float32)
            self.assertEqual(x.shape, (56, 2048))
            np.testing.assert_allclose(np.mean(x*x, axis=1), 1, atol=1e-6)
            calls.append(1)
            x *= -1
            return x

        report = probe.run(embed, transform)
        self.assertEqual(inputs, sorted(vectors))
        self.assertEqual(calls, [1])
        self.assertLess(len(json.dumps(report, allow_nan=False)), 3000)
        self.assertEqual((report['fit'], report['test']), (32, 24))
        self.assertTrue(report['role_swap'])
        paths = report['paths']
        self.assertEqual(paths['word']['ties'], 24)
        self.assertEqual(paths['chars']['points'], 14.5)
        for key in ('embedding', 'mlp'):
            self.assertEqual(paths[key]['topic_hits'], [6, 6, 6, 6])
            self.assertTrue(paths[key]['signal'])
            self.assertEqual(paths[key]['previous_topic']['ties'], 24)
            self.assertLess(paths[key]['permuted']['q95'], 24)
        self.assertEqual(paths['mlp']['old_head']['hits'], 0)
        self.assertEqual(paths['mlp']['old_head']['ties'], 0)
        self.assertFalse(paths['mlp']['added_value'])
        self.assertEqual(paths['residual']['ties'], 24)
        self.assertFalse(paths['residual']['signal'])
        self.assertEqual(probe.run(vectors.__getitem__, lambda x: -x), report)

    def test_constant_features_abstain(self):
        report = probe.run(lambda w: np.ones(2048, np.float32), np.zeros_like)
        for key in ('embedding', 'mlp', 'residual'):
            p = report['paths'][key]
            self.assertEqual((p['hits'], p['ties'], p['permuted']['mean']), (0, 24, 12))
            self.assertFalse(p['signal'])

    def test_malformed_callbacks(self):
        good = np.ones(2048, np.float32)
        for bad in (good[:1], good.astype(np.float64), good * np.nan):
            with self.assertRaises(ValueError):
                probe.run(lambda w: bad, lambda x: x)
        for fn in (lambda x: x[0], lambda x: x.astype(np.float64), lambda x: x*np.inf):
            with self.assertRaises(ValueError):
                probe.run(lambda w: good, fn)
