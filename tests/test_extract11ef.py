"""Real ASCII BPE with a tiny synthetic causal block and no checkpoint access."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

from scripts import extract11ef as ef
from vibeweights.front11cy import Front


class Synthetic(Front):
    def __init__(self):
        # The article deliberately splits into three pieces.
        tokens = [b'T', b'h', b'e', b' ', b'a', b'b', b' a', b' b']
        self.ranks = dict(zip(tokens, range(1, 9), strict=True))
        self.cfg = dict(hidden_size=2, hc_count=2)
        self.calls = []
        self.macs = np.int64(19)

    def embeddings(self, ids):
        return np.array([[i, -i] for i in ids], dtype=np.float32)

    def block(self, x, idx, *, augmented):
        self.calls.append((x.shape, idx, augmented))
        return {}, x.cumsum(axis=1), SimpleNamespace(macs=self.macs)

    def read(self, streams):
        return streams[:, :, 0] * 2


class ExtractTest(unittest.TestCase):
    def setUp(self):
        path = patch.object(sys, 'path', [str(Path(__file__).resolve().parents[1]/'scripts'), *sys.path])
        path.start()
        self.addCleanup(path.stop)
        self.front = Synthetic()
        loader = patch.object(ef, 'Front', return_value=self.front)
        self.load = loader.start()
        self.addCleanup(loader.stop)

    def test_pins_suffix_means_and_routed_work(self):
        x, y, trace = ef.extract('synthetic', ('a', 'bb'))
        self.load.assert_called_once_with('synthetic', dict(
            depth=1, front='df3df67eac9bb2a2a3efbec94aa78f2789d431fe1da19e81caf8b9510a291fd9',
            mlps=[dict(pin='78cbb3dbd154597c862780255b3c82263eda4b24cfd00e58adb7bb1caeeeaa5a')]))
        # IDs [1,2,3 | 7] and [1,2,3 | 8,6]. Keep article history but omit
        # its own states. Mean of the second suffix after mixing is (28+40)/2.
        self.assertEqual(self.front.calls, [((1, 4, 2, 2), 0, False), ((1, 5, 2, 2), 0, False)])
        for matrix, expected, key in ((x, [[7, -7], [7, -7]], 'inputs'),
                                      (y, [[26, -26], [34, -34]], 'outputs')):
            self.assertEqual(matrix.dtype, np.float64)
            np.testing.assert_array_equal(matrix, expected)
            self.assertEqual(trace[key], sha256(np.array(expected, '<f8').tobytes()).hexdigest())
        self.assertEqual(trace['pieces'], [1, 2])
        self.assertEqual((trace['tokens'], trace['calls'], trace['macs']), (9, 2, 38))
        self.assertEqual(json.loads(json.dumps(trace, allow_nan=False)), trace)

    def test_bad_inventory_precedes_loading(self):
        for words in ((), ['a'], ('bb', 'a'), ('a', 'a'), ('A',), ('é',), ('a b',),
                      ('a-b',), ('',), (1,), ('a'*1021,)):
            with self.assertRaises(ValueError):
                ef.extract('synthetic', words)
        self.load.assert_not_called()

    def test_no_silent_fallback(self):
        with patch.object(self.front, 'tokenize', side_effect=([1], [1, 2], [3])):
            with self.assertRaisesRegex(ArithmeticError, 'boundary'):
                ef.extract('synthetic', ('a',))
        self.assertFalse(self.front.calls)
        with patch.object(self.front, 'read', return_value=np.full((1, 4, 2), np.nan)):
            with self.assertRaisesRegex(ArithmeticError, 'readout'):
                ef.extract('synthetic', ('a',))
        self.front.macs = 0
        with self.assertRaisesRegex(ArithmeticError, 'routed'):
            ef.extract('synthetic', ('a',))
