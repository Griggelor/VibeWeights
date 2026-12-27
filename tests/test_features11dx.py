"""Synthetic segmentation, causal states, and detached first-block contracts."""
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import features11dx as dx
from vibeweights import front11cy as cy


REQUEST = ('Ax vv B Zz', ('Zz', 'Ax', 'B'), 'vv')


class Synthetic(cy.Front):
    """Real BPE, broadcast and shape conventions. Prefix sums expose off-by-one errors."""
    def __init__(self):
        tokens = [b'A', b'x', b' ', b'v', b'B', b'Z', b'z', b' B', b' v']
        self.ranks = dict(zip(tokens, range(1, 10), strict=True))
        self.cfg = cy.SPEC
        self.calls = 0

    def embeddings(self, ids):
        return np.repeat(np.array(ids, dtype='f')[:, None], 2048, axis=1)

    def block(self, x, idx, *, augmented):
        assert idx == 0 and not augmented and x.shape == (1, 8, 4, 2048)
        self.calls += 1
        return {}, x.cumsum(axis=1), SimpleNamespace(macs=77)

    def read(self, streams):
        return streams[:, :, 0] * 2


class Features(unittest.TestCase):
    def setUp(self):
        self.front = Synthetic()
        loader = patch.object(dx, 'Front', return_value=self.front)
        self.load = loader.start()
        self.addCleanup(loader.stop)

    def test_alignment_lookahead_and_end_of_sentence(self):
        # IDs: 1 2 | 9 4 | 8 | 3 6 7. The first token after B is a standalone space.
        root = Path('synthetic')
        with dx.features(root) as f:
            raw = f.inputs(*REQUEST)
            self.assertEqual(self.front.calls, 0)
            full = f(*REQUEST)
            self.assertEqual(f.stats, dict(calls=1, tokens=8, split_names=2,
                                           split_verbs=1, routed_macs=77))
            self.assertEqual(full.shape, (3, 4096))
            np.testing.assert_array_equal(raw, np.repeat([[16/3, 16/3], [1.5, 9], [8, 3]],
                                                         2048, axis=1).astype('f'))
            np.testing.assert_array_equal(full, np.repeat([[200/3, 200/3], [4, 24], [48, 54]],
                                                          2048, axis=1).astype('f'))
            text, names, verb = REQUEST
            np.testing.assert_array_equal(f(text, names[::-1], verb), full[::-1])
        self.assertEqual(self.front.calls, 2)
        self.load.assert_called_once_with(root, dict(depth=1, front=dx.FRONT,
                                                     mlps=[dict(pin=dx.MLP)]))
        with self.assertRaises(RuntimeError):
            f.inputs(*REQUEST)

    def test_real_native_context_changes_suffix_without_cross_call_state(self):
        # Synthetic weights and a zero MLP. Exercise the real front's unpack,
        # context, residual injection and readout without any donor files.
        native = cy.Front.__new__(cy.Front)
        native.ranks = self.front.ranks
        native.rows = {i: i for i in range(10)}
        native.depth = 1
        native.cfg = dict(cy.SPEC, layer_types=['linear_attention'], hc_count=2, hc_lowrank=2,
                          linear_num_key_heads=1, linear_num_value_heads=1,
                          linear_key_head_dim=4, linear_value_head_dim=4)
        rng = np.random.default_rng(42)
        native.table = (rng.integers(2**32, size=(10, 512), dtype=np.uint32),
                        np.full((10, 32), 1/128, 'f'), np.full((10, 32), -1, 'f'))
        native.weights = [{k: rng.normal(0, .05, shape).astype('f')
                           for k, shape in cy.shapes(native.cfg).items()}]
        native.mixer = {k.split('.', 1)[1]: w for k, w in native.weights[0].items()
                        if k.startswith('attn_hyper_connection.') and 'block_inject' not in k}
        native.mlps = [SimpleNamespace(forward=lambda x, **kw: (np.zeros_like(x),
                                                               SimpleNamespace(macs=0)))]
        self.load.return_value = native
        changed = ('Zx vv B Zz', ('Zz', 'Zx', 'B'), 'vv')
        with dx.features('.') as f:
            a = f(*REQUEST)
            b = f(*changed)
            np.testing.assert_array_equal(f.inputs(*REQUEST)[2], f.inputs(*changed)[2])
            self.assertGreater(np.linalg.norm(a[2]-b[2]), 1e-6)
            np.testing.assert_array_equal(f(*REQUEST), a)

    def test_malformed_requests_rejected_before_block(self):
        text, names, verb = REQUEST
        with dx.features('.') as f:
            for request in [(text, names[:2], verb), (text, ('Ax', 'B', 'B'), verb),
                            (text, names, 'B'), (text, names, 'v'), (text, names, 'é'),
                            (text, ('A', 'B', 'Zz'), verb), (text+' B', names, verb),
                            (text+' vv', names, verb), (text+'.', names, verb),
                            (text+' A'*64, names, verb)]:
                with self.subTest(request=request), self.assertRaises(ValueError):
                    f(*request)
            self.assertEqual(self.front.calls, 0)
            self.assertEqual(f.stats['calls'], 0)

    def test_alignment_drift_nonfinite_and_context_exit(self):
        tokenize = self.front.tokenize
        with self.assertRaisesRegex(ArithmeticError, 'alignment'), dx.features('.') as f:
            self.front.tokenize = lambda t: [8, 8] if t == ' B' else tokenize(t)
            f(*REQUEST)
        with self.assertRaises(RuntimeError):
            f(*REQUEST)
        self.front.tokenize = tokenize
        self.front.read = lambda x: np.full((1, 8, 2048), np.nan)
        with dx.features('.') as f, self.assertRaisesRegex(ArithmeticError, 'states'):
            f(*REQUEST)
        self.assertEqual(f.stats['calls'], 0)


if __name__ == '__main__':
    unittest.main()
