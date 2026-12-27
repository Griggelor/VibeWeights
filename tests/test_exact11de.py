"""Small physical W8 donor, independent dense values and release after donor removal."""
from hashlib import sha256
import json
from pathlib import Path
import string
import struct
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

from vibeweights.exact11de import Exact, export, options
from vibeweights.native11cr import EMBED
from vibeweights.tensor11cn import SafeTensorSet


RULES = (('Al', 'a', 'Bo', False), ('Al', 'b', 'Bo', True))
FACTS = (('Al', 'c', 'Bo'), ('Bo', 'd', 'Al'))


def _donor(path):
    # 'bc' has priority over 'ab'. Neither a space nor an uppercase token is reachable.
    tokens = [b' ', b'abcD', b'bc', b' abc', b'ab', b'A'] + [
        bytes([ch]) for ch in string.ascii_lowercase.encode()]
    ranks = dict(reversed([(token, i) for i, token in enumerate(tokens)]))
    i = np.arange(len(tokens))[:, None]
    j = np.arange(2048)[None, :]
    codes = ((i*11 + j*71 + j//64) % 256).astype('u1')
    scales = (((i + j[:, ::64]//64) % 5 - 2)/4).astype('<f4')
    offsets = ((i - j[:, ::64]//64)/2).astype('<f4')
    for token, coordinate in [(b'a', 0), (b'c', 0), (b'b', 2047), (b'd', 2047)]:
        row = ranks[token]
        codes[row] = 0
        codes[row, coordinate] = 255
        scales[row] = 1.
        offsets[row] = 0.
    # Derive the oracle before the conversion to little-endian words and BF16.
    dense = codes.astype(float)*np.repeat(scales, 64, axis=1) + np.repeat(offsets, 64, axis=1)
    header, data = {}, bytearray()
    for field, kind, array in [('biases', 'BF16', offsets), ('weight', 'U32', codes.view('<u4')),
                               ('scales', 'BF16', scales)]:
        start = len(data)
        if kind == 'BF16':
            array = (array.view('<u4') >> 16).astype('<u2')
        data.extend(array.tobytes())
        header[EMBED+'.'+field] = dict(dtype=kind, shape=array.shape, data_offsets=[start, len(data)])
    meta = json.dumps(header).encode()
    path.write_bytes(struct.pack('<Q', len(meta)) + meta + data)
    return ranks, {token: dense[idx] for token, idx in ranks.items()}


def _counts():
    counts = np.zeros((32, 4), dtype='<u4')
    counts[9, 0] = 5
    counts[10, 1] = 1
    counts[8, 2] = 7
    return counts


class ExactContract(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.donor = Path(tmp.name)/'original.safetensors'
        self.package = Path(tmp.name)/'detached.de'
        self.ranks, self.expected = _donor(self.donor)

    def transfer(self):
        pin = sha256(self.donor.read_bytes()).hexdigest()
        with SafeTensorSet([self.donor], expected={self.donor: pin}) as tensors:
            digest = export(SimpleNamespace(ranks=self.ranks, tensors=tensors), _counts(), self.package)
        self.donor.unlink()
        self.assertEqual(digest, sha256(self.package.read_bytes()).hexdigest())
        return digest

    def test_detached_rank_order_exact_vectors_and_byte_accounting(self):
        digest = self.transfer()
        for _ in range(2):
            with Exact(self.package, digest) as model:
                self.assertEqual(model.payload, 0)
                np.testing.assert_array_equal(model.counts, _counts())
                retained = [b'bc', b'ab'] + [bytes([v]) for v in string.ascii_lowercase.encode()]
                self.assertEqual(model.ranks, {t: i for i, t in enumerate(retained)})
                rows = 0
                for text, tokens in ([(t.decode(), [t]) for t in retained]
                                     + [('abc', [b'a', b'bc']), ('zbcx', [b'z', b'bc', b'x'])]):
                    total = sum(self.expected[t] for t in tokens)
                    oracle = total / np.sqrt(sum(float(x*x) for x in total))
                    np.testing.assert_allclose(model.vector(text), oracle, rtol=0., atol=1e-14)
                    rows += len(tokens)
                    self.assertEqual(model.payload, 2176*rows)
            with self.assertRaises(ValueError):
                model.vector('a')

    def test_prediction_includes_class_zero_and_order_reversal(self):
        digest = self.transfer()
        with Exact(self.package, digest) as model:
            for word in ('A', 'a b', ' ab', 'a'*65, ''):
                with self.assertRaises(ValueError):
                    model.vector(word)
            self.assertEqual(model.payload, 0)
            self.assertEqual(model.predict(RULES, FACTS, False), 0)
            self.assertEqual(model.payload, 4*2176)
            self.assertEqual(model.predict(RULES, FACTS[::-1], False), 0)
            self.assertIsNone(model.predict(RULES, FACTS, True))

    def test_fault_before_publication_and_existing_target_protection(self):
        # Alter one code only on the writer pass. A fresh comparison must catch it.
        original = SafeTensorSet.rows
        touched = []

        def damaged(source, name, start, stop):
            values = original(source, name, start, stop)
            if name == EMBED+'.weight' and not touched:
                values = values.copy()
                values[self.ranks[b'a'] - start, -1] ^= 1
                touched.append(name)
            return values

        with SafeTensorSet([self.donor]) as tensors:
            lex = SimpleNamespace(ranks=self.ranks, tensors=tensors)
            with patch.object(SafeTensorSet, 'rows', damaged), self.assertRaises(ArithmeticError):
                export(lex, _counts(), self.package)
            self.assertEqual(touched, [EMBED+'.weight'])
            self.assertFalse(self.package.exists())
            self.package.write_bytes(b'prior work')
            with self.assertRaises(FileExistsError):
                export(lex, _counts(), self.package)
            self.assertEqual(self.package.read_bytes(), b'prior work')

    def test_wrong_digest_mutation_and_truncation(self):
        digest = self.transfer()
        raw = self.package.read_bytes()
        wrong = raw.replace(b'11de-1', b'11de-0', 1)
        self.assertNotEqual(wrong, raw)
        for data, pin in [(wrong, sha256(wrong).hexdigest()), (raw, '0'*64), (raw[:-1] + bytes([raw[-1] ^ 1]), digest),
                          (raw[:-1], sha256(raw[:-1]).hexdigest()),
                          (raw+b'!', sha256(raw+b'!').hexdigest())]:
            self.package.write_bytes(data)
            with self.assertRaises(ValueError):
                with Exact(self.package, pin):
                    self.fail('accepted invalid packet')

    def test_options_are_ordered_and_ambiguity_is_local(self):
        counts = _counts()
        self.assertEqual(options(counts, RULES, FACTS, False), (0, 1))
        self.assertEqual(options(counts, RULES, FACTS[::-1], False), (1, 0))
        self.assertEqual(options(counts, RULES, FACTS, True), (None, None))
        neither = (('Bo', 'c', 'Al'), ('Bo', 'd', 'Al'))
        self.assertEqual(options(counts, RULES, neither, False), (2, 2))
        counts[9, 3] = 1
        self.assertEqual(options(counts, RULES, FACTS, False), (None, 1))
        counts[9, :] = 0
        self.assertEqual(options(counts, RULES, FACTS[::-1], False), (1, None))
