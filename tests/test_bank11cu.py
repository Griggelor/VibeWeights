"""Selector controls with synthetic non-semantic word identities."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import bank11cu as bank
from holdout11cv import FRESH


class Bank(unittest.TestCase):
    def setUp(self):
        # Distinct dummy words allow changing test polarity without touching FRESH.
        names = iter('test'+chr(97+i//16)+chr(97+i%16) for i in range(32))
        self.fresh = {k: [[next(names) for _ in range(4)] for _ in range(2)]
                      for k in bank.cs.WORDS}

    def test_cv_selection_is_blind_to_both_test_groups(self):
        # Orthogonal word IDs would give perfect resubstitution but 4/8 in CV.
        # Four fake blocks collapse just one topic each into two opposing vectors.
        code = {}
        for t, (topic, groups) in enumerate(bank.cs.WORDS.items()):
            for j, words in enumerate([g.split() for g in groups] + self.fresh[topic]):
                for w in words:
                    code[w] = t, (-1 if j % 2 == 0 else 1), j >= 2
        ids = {w: i for i, w in enumerate(sorted(code))}
        signs = np.zeros((88, 4), dtype=np.float32)
        for word, (topic, sign, held) in code.items():
            signs[ids[word], topic] = sign
        identity = np.eye(88, 2048, dtype=np.float32)
        embeds, calls = [], []

        def embed(w):
            embeds.append(w)
            return identity[ids[w]]

        blocks = [3, 12, 30, 39]

        def transform(i):
            def op(x):
                calls.append(i)
                self.assertEqual(x.shape, identity.shape)
                self.assertEqual(x.dtype, np.float32)
                np.testing.assert_array_equal(x.argmax(axis=1), np.arange(88))
                np.testing.assert_allclose((x*x).mean(axis=1), 1, atol=1e-6)
                x.fill(0)  # Test that other layers and the residual see pristine inputs.
                if i in blocks:
                    x[:, -1] = signs[:, blocks.index(i)]
                return x
            return op

        def run(order):
            return bank.run(embed, ((i, transform(i)) for i in order), self.fresh)

        result = run(range(39, -1, -1))
        self.assertEqual(calls, list(range(39, -1, -1)))
        self.assertEqual(embeds, sorted(code))
        self.assertEqual(result['chosen'], ['M03', 'M12', 'M30', 'M39'])
        self.assertEqual(result['cv']['embedding'], [4]*4)
        self.assertEqual(result['cv']['selected'], [8]*4)
        self.assertEqual(result['cv']['tied_best'], [2]*4)
        self.assertLess(len(json.dumps(result, allow_nan=False)), 3000)
        self.assertEqual(result, run(range(40)))
        for key, n in [('known', 24), ('fresh', 32)]:
            row = result[key]
            self.assertEqual(row['n'], n)
            self.assertEqual(row['embedding']['ties'], n)
            self.assertEqual(row['selected']['hits'], n)
            self.assertEqual(row['selected']['better'], n)
            self.assertEqual(row['vote']['hits'], n)
            self.assertEqual(len(row['points']), 81)
            self.assertEqual(row['points'][79:], [n*5/8]*2)
        # Reverse all held-out effects. A test-driven chooser would now abstain.
        for w, (_, _, held) in code.items():
            if held:
                signs[ids[w]] *= -1
        flipped = run(range(40))
        self.assertEqual(flipped['chosen'], result['chosen'])
        self.assertEqual(flipped['cv'], result['cv'])
        for key in ('known', 'fresh'):
            self.assertEqual(flipped[key]['selected']['worse'], flipped[key]['n'])

    def test_actual_inventory_and_dead_blocks(self):
        with np.errstate(all='raise'):
            r = bank.run(lambda w: np.zeros(2048, 'f'),
                         ((i, np.zeros_like) for i in range(40)), FRESH)
        self.assertEqual(r['candidates'], 81)
        self.assertEqual(r['chosen'], ['embedding']*4)
        self.assertEqual(r['cv']['tied_best'], [81]*4)
        self.assertEqual(r['known']['chars']['points'], 14.5)
        for key in ('known', 'fresh'):
            for mode in ('embedding', 'vote', 'selected', 'word'):
                self.assertEqual(r[key][mode]['ties'], r[key]['n'])

    def test_missing_duplicate_and_bad_layers(self):
        for order in ([0], [1, 1], [True], [-1], [40]):
            with self.subTest(order=order), self.assertRaises(ValueError):
                bank.run(lambda w: np.ones(2048, 'f'), ((i, np.zeros_like) for i in order),
                         self.fresh)
        for op in (lambda x: x[0], lambda x: x.astype(float), lambda x: x*np.nan):
            with self.assertRaisesRegex(ValueError, 'FP32'):
                bank.run(lambda w: np.ones(2048, 'f'), [(0, op)], self.fresh)

    def test_inventory_errors_precede_embedding(self):
        def forbidden(w):
            self.fail('unexpected embedding')
        for bad in ('cold', 'frigid', 'testba', 'Hot', 'blue sky', 'éclair', 1):
            self.fresh['temperature'][0][0] = bad
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                bank.run(forbidden, [], self.fresh)
        del self.fresh['temperature']
        with self.assertRaises(ValueError):
            bank.run(forbidden, [], self.fresh)
