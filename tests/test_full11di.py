"""Native full attention, independent FP64 and short-text domain checks."""
from pathlib import Path
import sys
import unittest

import numpy as np

from vibeweights import front11cy, full11di as di

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import fourth11di
import oracle11di


class Full(unittest.TestCase):
    def setUp(self):
        self.cfg = dict(front11cy.SPEC, **di.SPEC,
                        layer_types=['linear_attention']*3+['full_attention'])
        front11cy._check(self.cfg, 4)
        self.cfg.update(hidden_size=9, hc_lowrank=3, num_attention_heads=4)
        rng = np.random.default_rng(413)
        self.w = {k: rng.normal(0, .17, s).astype('f') for k, s in di.shapes(self.cfg).items()}
        self.x = rng.normal(size=(2, 9, 4, 9)).astype('f')

    def test_batch_agrees_with_individual_complex_prefixes(self):
        actual = di.context(self.x, self.w, self.cfg)
        for i, x in enumerate(self.x):
            for key, ref in oracle11di.reference(x, self.w, self.cfg).items():
                self.assertEqual(actual[key].dtype, np.float32)
                np.testing.assert_allclose(actual[key][i], ref, atol=3e-6, rtol=2e-5)

    def test_causality_and_interventions(self):
        def read(x, **kw):
            return di.context(x, self.w, self.cfg, **kw)['branch']
        changed = self.x.copy()
        changed[0, 3:] *= -1
        z = read(self.x)
        v = read(changed)
        np.testing.assert_array_equal(v[0, :3], z[0, :3])
        np.testing.assert_array_equal(v[1], z[1])
        for item in (read(self.x, rotary=False), read(self.x, diagonal=True), v):
            self.assertGreater(np.linalg.norm(z-item), 1e-3)
            np.testing.assert_allclose(z[:, 0], item[:, 0], atol=1e-6)
        np.testing.assert_allclose(read(self.x, diagonal=True),
                                   read(self.x.reshape(-1, 1, 4, 9)).reshape(z.shape), atol=3e-6)

    def test_domain_and_fail_closed(self):
        x = np.repeat(self.x[:1, :1], 128, axis=1)
        self.assertTrue(np.isfinite(di.context(x, self.w, self.cfg)['branch']).all())
        for z in (np.concatenate([x, x[:, :1]], axis=1), self.x[:, :0], self.x.astype(float),
                  np.full_like(self.x, np.nan)):
            with self.assertRaises(ValueError):
                di.context(z, self.w, self.cfg)
        for change in (dict(indexer_budget=64), dict(indexer_compress_ratio=3), dict(head_dim=128),
                       dict(num_key_value_heads=3), dict(attention_bias=True), dict(rope_parameters={}),
                       dict(layer_types=['linear_attention']*4)):
            with self.assertRaises(ValueError):
                di.context(self.x, self.w, {**self.cfg, **change})
        with self.assertRaises(ValueError):
            di.context(self.x, dict(self.w, rogue=np.zeros(1)), self.cfg)
        self.w['self_attn.q_norm.weight'][0] = np.inf
        with self.assertRaises(ValueError):
            di.context(self.x, self.w, self.cfg)

    def test_gate_requires_improvement_over_every_arm_and_same_predictions(self):
        def row(pin, n):
            return dict(pred_sha256=pin, correct=n, unsupported=0, by_split=dict(theme=n, wording=0, reversal=0))
        arms = {k: row(v, 2) for k, v in fourth11di.PREVIOUS.items()}
        data = dict(data_sha256=fourth11di.CORPUS, ngrams=arms.pop('ngrams'), features=arms)
        arms.update({'4': row('new', 4), 'pre': row('partial', 3)})
        self.assertTrue(fourth11di.compare(data))
        for change in (row("new", 3), dict(unsupported=1), dict(by_split=dict(theme=1, wording=3, reversal=0))):
            arms['4'] = dict(row('new', 4), **change)
            self.assertFalse(fourth11di.compare(data))
        for bad in (dict(correct=193), dict(unsupported=-1), dict(by_split={}),
                    dict(by_split=dict(theme=3, wording=0, reversal=0))):
            arms['4'] = dict(row('new', 4), **bad)
            with self.assertRaises(ArithmeticError):
                fourth11di.compare(data)
        arms['4'] = row('new', 4)
        arms['3']['pred_sha256'] = 'mismatch'
        with self.assertRaises(ArithmeticError):
            fourth11di.compare(data)
