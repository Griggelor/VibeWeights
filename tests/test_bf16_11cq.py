"""Small real BF16 wire format, independent scalar SwiGLU reference."""
from hashlib import sha256
import json
from math import exp
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from vibeweights import bf16_11cq as cq


GATE = [[1, -2, 0], [0, 0.5, 1]]
UP = [[-1, 0, 2], [1, 1, 0]]
DOWN = [[1, 0], [0, -2], [1, 0.25]]
P = 'core_ops.L08.'


def matrices():
    return {
        P+'gate_up': [[[0]*3]*4, GATE+UP],
        P+'down': [[[0]*2]*3, DOWN],
        P+'sh_gate': GATE,
        P+'sh_up': UP,
        P+'sh_down': DOWN,
    }


def wire(data, fp32=None):
    header = {}
    payload = bytearray()
    for key, values in data.items():
        a = np.asarray(values, '<f4')
        start = len(payload)
        # Independent encoding by selecting the high two bytes of each exact float.
        payload.extend(a.tobytes() if key == fp32 else
                       a.view('u1').reshape(-1, 4)[:, 2:].tobytes())
        header[key] = dict(dtype='F32' if key == fp32 else 'BF16',
                           shape=a.shape, data_offsets=[start, len(payload)])
    block = json.dumps(header).encode()
    block += b' ' * (-len(block) % 8)
    return len(block).to_bytes(8, 'little') + block + payload


def reference(x):
    a, b, c = x
    g, h = a - 2*b, b/2 + c
    p = g / (1 + exp(-g)) * (2*c - a)
    q = h / (1 + exp(-h)) * (a + b)
    return [p, -2*q, p + q/4]


class Checkpoint(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'mini.safetensors'
        self.install(matrices())

    def install(self, data, fp32=None):
        body = wire(data, fp32)
        self.path.write_bytes(body)
        self.enter_patch(patch.multiple(cq, U17D_SHA256=sha256(body).hexdigest(),
                                        U17D_BYTES=len(body), _HIDDEN=3))

    def enter_patch(self, p):
        p.start()
        self.addCleanup(p.stop)

    def test_extract_detach_reload(self):
        x = [[1, 2, 3], [2, -1, 0], [0, 1, -2]]
        expected = [reference(row) for row in x]
        from vibeweights.tensor11cn import SafeTensorSet
        with patch.object(SafeTensorSet, '__getitem__', side_effect=AssertionError('full bank')):
            local = cq.load_u17d_expert(self.path, 8, 1)
            other = cq.load_u17d_expert(self.path, 8, 0)
        universal = cq.load_u17d_expert(self.path, 8, None)
        self.path.unlink()
        np.testing.assert_array_equal(other(x), np.zeros((3, 3)))
        for op in (local, universal):
            blob = op.pack()
            recovered = cq.restore(blob, sha256(blob).hexdigest())
            self.assertEqual((recovered.layer, recovered.expert), (8, op.expert))
            np.testing.assert_allclose(recovered(x), expected, rtol=2e-6, atol=1e-6)
            np.testing.assert_allclose(op(x[0]), expected[0], rtol=2e-6, atol=1e-6)
            self.assertEqual(recovered.pack(), blob)
            self.assertTrue(np.isfinite(op([-1000, 0, -1000])).all())
            self.assertEqual(op(x).dtype, np.float32)

    def test_pins_and_bad_selection(self):
        for layer, expert in ((8, 2), (36, 0), (False, 1), (8, True), (8, -1), (8, 0.2)):
            with self.subTest(layer=layer, expert=expert), self.assertRaises(ValueError):
                cq.load_u17d_expert(self.path, layer, expert)
        body = bytearray(self.path.read_bytes())
        body[-1] ^= 1  # Unselected branch must still be covered by the donor pin.
        for value in (body, body[:-1]):
            self.path.write_bytes(value)
            with self.assertRaises(ValueError):
                cq.load_u17d_expert(self.path, 8, 1)

    def test_bad_tensors(self):
        for key, value in [('down', np.zeros((2, 2, 3))),
                           ('gate_up', np.zeros((2, 5, 3))),
                           ('gate_up', np.full((2, 4, 3), np.nan)),
                           ('sh_down', np.zeros((2, 3)))]:
            data = matrices()
            data[P+key] = value
            self.install(data)
            with self.assertRaises(ValueError):
                cq.load_u17d_expert(self.path, 8, None if key.startswith('sh') else 1)
        self.install(matrices(), P+'down')
        with self.assertRaises(ValueError):
            cq.load_u17d_expert(self.path, 8, 1)

    def test_bad_payload_and_input(self):
        op = cq.load_u17d_expert(self.path, 8, 1)
        for x in ([1, 2], [[[]]], np.empty((0, 3)), [1, np.inf, 2], ['1']*3, [1j]*3):
            with self.assertRaises(ValueError):
                op(x)
        blob = op.pack()
        with self.assertRaises(ValueError):
            cq.restore(blob, '0'*64)
        for invalid in (b'', blob[:-1], blob+b'0', b'XX'+blob[2:],
                        blob[:4]+bytes(32)+blob[36:], blob[:-2]+b'\xc0\x7f'):
            with self.assertRaises(ValueError):
                cq.restore(invalid, sha256(invalid).hexdigest())
