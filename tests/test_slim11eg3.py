"""Pinned miniature R2, packed independently of the runtime writer."""
import base64
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from scripts import slim11eg3 as slim
from vibeweights import native11cr as cr


class SlimTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        tokens = [b'T', b'h', b'e', b' ', b'a', b'b', b' a', b' b', b'ab', b'x']
        (self.root/cr.TOKENIZER).write_bytes(b''.join(
            base64.b64encode(t)+b' %d\n' % i for i, t in enumerate(tokens)))
        pins = patch.dict(cr.DIGESTS)
        pins.start()
        self.addCleanup(pins.stop)
        self.pack()

    def pack(self, *, kind='U32', nonfinite=False):
        header = {}
        payload = bytearray()
        for part, dtype, width in (('weight', kind, 512), ('scales', 'BF16', 32),
                                   ('biases', 'BF16', 32)):
            start = len(payload)
            for i in range(10):
                if part == 'weight':
                    payload.extend((j+i) % 256 for j in range(2048))
                elif part == 'scales':
                    for group in range(32):
                        payload.extend(b'\x80\x7f' if nonfinite and i == 6 else
                                       (b'\x80\x3f' if group % 2 else b'\x00\x3f'))
                else:
                    payload.extend((b'\x80\xbf' if i == 5 else b'\x00\x40')*32)
            header[cr.EMBED+'.'+part] = dict(dtype=dtype, shape=[10, width],
                                             data_offsets=[start, len(payload)])
        raw = json.dumps(header).encode()
        (self.root/cr.BACKBONE).write_bytes(len(raw).to_bytes(8, 'little')+raw+payload)
        for name in (cr.TOKENIZER, cr.BACKBONE):
            cr.DIGESTS[name] = sha256((self.root/name).read_bytes()).hexdigest()

    def test_exact_suffix_means_and_io(self):
        matrix, trace = slim.extract(self.root, ('a', 'ab', 'abb', 'b'))
        # Leading space+a outranks ab. Repeated b contributes twice, read once.
        def value(i, j):
            return ((j+i) % 256)*(1 if j//64 % 2 else .5)+(-1 if i == 5 else 2)
        expected = np.array([[sum(value(i, j) for i in ids)/len(ids) for j in range(2048)]
                             for ids in ((6,), (6, 5), (6, 5, 5), (7,))], dtype='<f8')
        self.assertEqual(matrix.dtype, np.float64)
        self.assertEqual(matrix.astype('<f8').tobytes(), expected.tobytes())
        self.assertEqual(trace['inputs'], sha256(expected.tobytes()).hexdigest())
        self.assertEqual(trace['words'], sha256(b'a\nab\nabb\nb').hexdigest())
        self.assertEqual(trace['revision'], cr.R2)
        self.assertEqual(trace['pieces'], [1, 2, 3, 1])
        self.assertEqual((trace['rows'], trace['tokens'], trace['bytes_read']), (3, 19, 3*2176))
        backbone, tokenizer = [(self.root/p).stat().st_size for p in (cr.BACKBONE, cr.TOKENIZER)]
        self.assertEqual(trace['hashed_bytes'], backbone)
        self.assertEqual(trace['tokenizer_bytes'], tokenizer)
        self.assertEqual(trace['verified_bytes'], backbone+tokenizer)
        self.assertEqual(json.loads(json.dumps(trace, allow_nan=False)), trace)

    def test_digest_including_unused_row(self):
        for name in (cr.TOKENIZER, cr.BACKBONE):
            path = self.root/name
            original = path.read_bytes()
            path.write_bytes(original[:-1]+bytes([original[-1] ^ 1]))
            with self.assertRaisesRegex(ValueError, 'digest'):
                slim.extract(self.root, ('a',))
            path.write_bytes(original)

    def test_invalid_layout_and_values(self):
        self.pack(kind='I32')
        with self.assertRaisesRegex(ValueError, 'layout'):
            slim.extract(self.root, ('a',))
        self.pack(nonfinite=True)
        with self.assertRaisesRegex(ValueError, 'nonfinite'):
            slim.extract(self.root, ('a',))

    def test_inventory_and_boundary(self):
        for words in ((), ['a'], ('b', 'a'), ('a', 'a'), ('A',), ('é',), ('a b',), ('a'*1021,)):
            with self.assertRaisesRegex(ValueError, 'sorted'):
                slim.extract(None, words)
        with patch.object(cr.Lexicon, 'ids', side_effect=([1], [6], [1, 7])):
            with self.assertRaisesRegex(ArithmeticError, 'boundary'):
                slim.extract(self.root, ('a',))
