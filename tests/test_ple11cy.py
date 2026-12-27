"""Numerical and addressing controls independent of MLX and checkpoint files."""

import math
import unittest

import numpy as np

from vibeweights.ple11cy import _address, _conv, _norm, ple, ple_rows


R2 = dict(vocab_size=248320, eos_token_id=248044, ngram_size=3, heads_per_ngram=8,
          ngram_vocab_size_base=10_000_000, make_ngram_vocab_size_divisible_by=512,
          split_ngram_parts=128, ple_layer_ids=[2])
SMALL = dict(R2, hidden_size=2, hc_count=2, ple_embed_dim=4, ple_conv_kernel_size=3,
             rms_norm_eps=0.01, heads_per_ngram=1, ngram_vocab_size_base=5,
             make_ngram_vocab_size_divisible_by=8, split_ngram_parts=3)


def _case(n):
    rng = np.random.default_rng(42)
    shapes = dict(key_proj=(4, 4), value_proj=(2, 4), conv1d=(4, 3, 1),
                  norm_key=(4,), norm_query=(4,), norm_conv=(4,))
    w = {f"ple.{k}.weight": rng.normal(size=v) for k, v in shapes.items()}
    w.update({
        "ple.ple_embedding.layer_multipliers": np.array([23703573157769, 20109073645365, 8052911324071], dtype=np.int64),
        "ple.ple_embedding.ngram_heads_offsets": np.array([0, 5], dtype=np.int64),
        "ple.ple_embedding.ngram_heads_vocab_sizes": np.array([5, 7], dtype=np.int64),
    })
    return rng.normal(size=(n, 2, 2)), w


class TestPLE(unittest.TestCase):

    def test_native_rows_with_eos_and_padding(self):
        # Separate BigInt arithmetic with primes enumerated using SymPy.
        expected = [
            [5097905, 16381525, 21449311, 37957787, 46786705, 51985063, 66657877, 76448629,
             85379535, 92528020, 103389005, 110147972, 126786392, 139840695, 147128010, 155762002],
            [3113234, 14266228, 23387517, 32225576, 49203868, 55666952, 65589463, 72037208,
             87138826, 96227492, 106554948, 111018048, 122947960, 137469369, 147683879, 157356084],
            [4616340, 15660751, 24743405, 34304365, 46221402, 55098458, 61318230, 77981075,
             81939009, 97918695, 107426877, 117786425, 123857813, 130434437, 140585040, 157981962],
        ]
        ids = [1, 248319, 3]
        rows = ple_rows(ids, R2)
        assert rows == [[divmod(i, 1250028) for i in token] for token in expected]
        cfg = dict(R2, eos_token_id=[248044, 1])
        seq = ple_rows(ids + [248044] + ids, cfg)
        assert seq[:3] == seq[4:] == rows
        assert seq[3] != ple_rows([248044], R2)[0]
        assert ple_rows(ids, dict(R2, seed=1235)) != rows

    def test_remainder_shards(self):
        assert [_address(i, 16, 3) for i in range(16)] == [
            (s, r) for s, length in enumerate([6, 5, 5]) for r in range(length)
        ]

    def test_invalid_ids(self):
        for ids in [[], [True], [-1], [248320], [1.1]]:
            with self.subTest(ids=ids):
                with self.assertRaises(ValueError):
                    ple_rows(ids, R2)

    def test_fail_before_io(self):
        for mode in ["missing", "float", "changed", "transposed", "nan"]:
            with self.subTest(mode=mode):
                x, w = _case(1)
                key = "ple.ple_embedding.layer_multipliers"
                if mode == "missing":
                    del w[key]
                elif mode == "float":
                    w[key] = w[key].astype(float)
                elif mode == "changed":
                    w[key][0] += 1
                elif mode == "transposed":
                    w["ple.conv1d.weight"] = w["ple.conv1d.weight"].swapaxes(1, 2)
                else:
                    x[0, 0, 0] = np.nan
                with self.assertRaises(ValueError):
                    ple(x, [1], w, SMALL, lambda *_: self.fail("unexpected read"))

    def test_bad_row(self):
        for row in [np.zeros((1, 2)), [1., np.inf], [1, 2]]:
            with self.subTest(row=row):
                x, w = _case(1)
                with self.assertRaisesRegex(ValueError, "PLE row"):
                    ple(x, [1], w, SMALL, lambda *_: row)

    def test_stream_norm_and_dilated_impulse(self):
        x = np.array([[[3., 4.], [1., 0.]]])
        y = _norm(x, np.array([-1., 1., 2., 0.]), .5)
        np.testing.assert_allclose(y, [[[0, 8 / math.sqrt(13)], [3, 0]]])
        impulse = np.zeros((11, 2, 2))
        impulse[1, 1, 0] = 1
        kernel = np.ones((4, 3, 1))
        kernel[2, :, 0] = [-1., 2., 3.]
        target = np.zeros_like(impulse)
        for i, v in [(1, 3), (4, 2), (7, -1)]:
            target[i, 1, 0] = v / (1 + math.exp(-v))
        np.testing.assert_allclose(_conv(impulse, kernel, 3), target)

    def test_scalar_oracle_and_unique_io(self):
        ids = [0, 0, 0, 0, 1, 2, 248044, 0, 0, 0]
        x, w = _case(len(ids))
        seen = []

        def fetch(s, r):
            seen.append((s, r))
            return [s + 1., r - .25]

        result = ple(x, ids, w, SMALL, fetch)
        # Independent hash and shard arithmetic for prime tables 5 and 7.
        a, b, c = 23703573157769, 20109073645365, 8052911324071
        rows = []
        for t, token in enumerate(ids):
            prev = ids[t - 1] if t else 248044
            older = ids[t - 2] if t >= 2 and prev != 248044 else 248044
            pair = token * a ^ prev * b
            rows.append((pair % 5, 5 + ((pair ^ older * c) % 7)))
        assert set(seen) == {(int(r >= 6) + int(r >= 11), r if r < 6 else (r - 6) % 5)
                             for pair in rows for r in pair}
        assert len(set(seen)) == len(seen) < 2 * len(ids)

        def norm(v, name, j):
            scales = w[f"ple.norm_{name}.weight"][2*j:2*j+2] + 1
            return scales * v / math.sqrt((v[0]**2 + v[1]**2) / 2 + .01)

        expected = x.copy()
        state = np.empty_like(x)
        for t, pair in enumerate(rows):
            emb = [v for r in pair for v in ([1., r-.25] if r < 6 else
                                            [2., r-6.25] if r < 11 else [3., -.25])]
            value = w["ple.value_proj.weight"] @ emb
            for j in range(2):
                q = norm(x[t, j], "query", j)
                key = norm(w["ple.key_proj.weight"][2*j:2*j+2] @ emb, "key", j)
                score = sum(q * key) / math.sqrt(2)
                gate = math.copysign(math.sqrt(max(abs(score), 1e-6)), score) if score else 0
                branch = value / (1 + math.exp(-gate))
                state[t, j] = norm(branch, "conv", j)
                for d in range(2):
                    taps = w["ple.conv1d.weight"][2*j+d, :, 0]
                    z = sum(taps[i] * state[t+lag, j, d] for i, lag in enumerate([-6, -3, 0])
                            if t + lag >= 0)
                    expected[t, j, d] += branch[d] + z / (1 + math.exp(-z))
        np.testing.assert_allclose(result, expected, atol=2e-6, rtol=2e-6)
        np.testing.assert_allclose(ple(x[:2], ids[:2], w, SMALL, fetch), result[:2], atol=2e-6)

    def test_zero_gate_and_zero_branch(self):
        x, w = _case(1)
        w["ple.key_proj.weight"].fill(0)
        w["ple.conv1d.weight"].fill(0)
        w["ple.value_proj.weight"] = np.eye(2, 4)
        row = lambda *_: [2., 4.]
        np.testing.assert_allclose(ple(x, [1], w, SMALL, row), x + [1., 2.], atol=1e-6)
        w["ple.value_proj.weight"].fill(0)
        np.testing.assert_array_equal(ple(x, [1], w, SMALL, row), x.astype(np.float32))
