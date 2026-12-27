"""Exercise the native four-block path with small weights and a scalar replacement MLP."""
from contextlib import nullcontext, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import reference11dp as dp
from vibeweights import context11cy, full11di


class SmallMLP:
    def forward(self, x, *, norm_topk_prob):
        if not norm_topk_prob:
            raise AssertionError('missing normalization')
        return x/4, SimpleNamespace(indices=np.tile(np.arange(8), (len(x), 1)))


def fixture():
    front = object.__new__(dp.lab.cy.Front)
    front.depth = 4
    cfg = dict(full11di.SPEC)
    cfg.update(hc_count=2, hidden_size=64, hc_lowrank=4, num_attention_heads=2,
               linear_num_key_heads=1, linear_num_value_heads=2,
               linear_key_head_dim=8, linear_value_head_dim=8, linear_conv_kernel_dim=4,
               rms_norm_eps=1e-6, layer_types=['linear_attention']*3+['full_attention'],
               output_gate_type='sigmoid', ple_layer_ids=[2], vocab_size=248320,
               eos_token_id=248044, ngram_size=3, heads_per_ngram=8,
               ngram_vocab_size_base=10_000_000, make_ngram_vocab_size_divisible_by=512,
               split_ngram_parts=128, ple_embed_dim=2048, ple_conv_kernel_size=2)
    front.cfg = cfg
    front.rows = {65: 0, 66: 1, 67: 2}
    rng = np.random.default_rng(1168)
    front.table = (rng.integers(0, 2**32, (3, 16), dtype=np.uint32),
                   np.full((3, 1), .01, 'f'), np.full((3, 1), -1., 'f'))

    def sample(shapes):
        return {k: rng.normal(0, .07, size=v).astype('f') for k, v in shapes.items()}

    front.weights = [sample(context11cy.shapes(cfg)) for _ in range(3)] + [sample(full11di.shapes(cfg))]
    front.mixer = sample({'hc_norm.weight': (128,), 'input_mix_weight_down.weight': (4, 128),
                          'input_mix_weight_up.weight': (128, 4)})
    dims = dict(key_proj=(128, 2048), value_proj=(64, 2048), conv1d=(128, 2, 1),
                norm_query=(128,), norm_key=(128,), norm_conv=(128,))
    w = front.weights[1]
    w.update(sample({'ple.'+k+'.weight': v for k, v in dims.items()}))
    primes = [10000019, 10000079, 10000103, 10000121, 10000139, 10000141, 10000169, 10000189,
              10000223, 10000229, 10000247, 10000253, 10000261, 10000271, 10000303, 10000339]
    stem = 'ple.ple_embedding.'
    w[stem+'ngram_heads_vocab_sizes'] = np.array(primes, np.int64)
    w[stem+'ngram_heads_offsets'] = np.cumsum([0]+primes[:-1], dtype=np.int64)
    w[stem+'layer_multipliers'] = np.array([23703573157769, 20109073645365, 8052911324071], np.int64)
    front.mlps = [SmallMLP() for _ in range(4)]
    return front


def lookup(shard, index):
    return np.full(128, (shard+index) % 17/100, np.float32)


class Reference(unittest.TestCase):
    def setUp(self):
        self.front = fixture()
        self.record = dict(mlps=[dict(pin=str(i)) for i in range(4)])
        self.calls = []

        def expert(store, layer, x, norm):
            self.assertEqual(x.dtype, np.float64)
            self.assertTrue(norm)
            self.calls.append(layer)
            return .25*x, list(range(8)), None

        for name, value in [('SafeTensorSet', lambda *a, **k: nullcontext()), ('reference_r2', expert)]:
            p = patch.object(dp, name, value)
            p.start()
            self.addCleanup(p.stop)

    def verify(self):
        return dp.verify(self.front, Path('.'), self.record, lookup)

    def test_all_stages_all_positions_and_prefix(self):
        report = self.verify()
        self.assertTrue(report['accepted'], report)
        self.assertEqual(self.calls, [i for n in (2, 6) for i in range(4) for _ in range(n)])
        for k in ('primary', 'long', 'prefix_fp32', 'prefix_fp64'):
            self.assertEqual(len(report[k]['errors']), 34)
            self.assertIn('block2.ple', report[k]['errors'])
            self.assertIn('block4.readout', report[k]['errors'])
            self.assertEqual(report[k]['routing_mismatches'], [])

    def test_embedding_little_endian_and_sub_fp32_residual_propagation(self):
        self.front.table[0][0, 0] = 0xff030201
        x = dp.start64(self.front, [65])
        np.testing.assert_array_equal(x[0, 1, :4], np.array([1., 2., 3., 255.])*float(np.float32(.01))-1.)
        self.assertFalse(np.array_equal(x, self.front.start([65])))
        baseline = dp.sequence(self.front, Path('.'), self.record, lookup, [65])[0]
        real = dp.reference_r2

        def perturb(store, layer, v, norm):
            y, ids, _ = real(store, layer, v, norm)
            if layer == 0:
                y[0] += 1e-11
            return y, ids, None

        with patch.object(dp, 'reference_r2', perturb):
            changed = dp.sequence(self.front, Path('.'), self.record, lookup, [65])[0]
        for stage in ('block2.ple', 'block3.mlp', 'block4.readout'):
            np.testing.assert_array_equal(changed[0][stage], baseline[0][stage])
            self.assertFalse(np.array_equal(changed[1][stage], baseline[1][stage]))
        np.testing.assert_array_equal(changed[1]['block1.output'].astype('f'),
                                      baseline[1]['block1.output'].astype('f'))
        self.assertNotEqual(dp.digest(changed[1]), dp.digest(baseline[1]))

    def test_late_order_change_without_state_change_rejected(self):
        real = dp.reference_r2

        def swap(*args):
            y, ids, _ = real(*args)
            if len(self.calls) == 32:
                ids[-2:] = [7, 6]
            return y, ids, None

        with patch.object(dp, 'reference_r2', swap):
            report = self.verify()
        self.assertFalse(report['accepted'])
        self.assertEqual(report['long']['routing_mismatches'], [[4, 5]])
        self.assertLess(report['max_error'], 1e-4)

    def test_prefix_independently_rejects_small_opposite_errors(self):
        real = self.front.read

        def shift(x):
            return real(x)*(1.00007 if x.shape[1] == 2 else .99993)

        with patch.object(self.front, 'read', shift):
            report = self.verify()
        self.assertFalse(report['accepted'])
        for key in ('primary', 'long', 'prefix_fp64'):
            self.assertEqual(report[key]['failures'], [])
        self.assertEqual(report['prefix_fp32']['failures'][0]['stage'], 'block1.readout')

    def test_refuses_silent_cast_or_invalid_selection(self):
        with patch.object(dp.lab, 'reference_ple', side_effect=lambda x, *_: x.astype('f')):
            with self.assertRaisesRegex(ArithmeticError, 'FP64 block2.ple'):
                self.verify()
        for bad in ([1]*8, range(7), range(-1, 7), np.arange(8, dtype=float)):
            with self.assertRaises(ArithmeticError):
                dp._routes([bad], 1)

    def test_bad_middle_token_cannot_hide_behind_large_norm(self):
        expected = np.array([[1e6], [1.], [1e6]])
        actual = expected.copy()
        actual[1] += .001
        data = dp.compare({'x': actual}, {'x': expected}, 3)
        self.assertAlmostEqual(data['max_error'], .001)
        self.assertEqual(data['failures'][0]['token'], 1)

    def test_negative_report_preserved_and_replay_checked(self):
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(StringIO()), \
                patch.object(dp.lab.cy, 'Front', return_value=self.front), \
                patch.object(dp.lab, 'plan', return_value=set()), \
                patch.object(dp.lab, 'load_rows', return_value=lookup):
            root = Path(folder)
            (root/'recipe.json').write_text(json.dumps(dict(record=self.record, table={})))
            with patch.object(dp.lab.pe, 'ple', side_effect=lambda x, *_: x):
                dp.run(root, False)
                dp.run(root, True)
            result = json.loads((root/'report.json').read_bytes())['technical']
            self.assertFalse(result['accepted'])
            self.assertEqual(result['long']['failures'][0]['stage'], 'block2.ple')
            with self.assertRaisesRegex(ArithmeticError, 'restart drift'):
                dp.run(root, True)
