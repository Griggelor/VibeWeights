"""Small independent DC truth tables, scalar compression oracle and damaged packets."""
from hashlib import sha256
from itertools import product
from pathlib import Path
import string
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from vibeweights.binding11dc import Binding, align, answer, compress, fit


RULES = (('Al', 'a', 'Bo', False), ('Al', 'b', 'Bo', True))
OBS = (('Al', 'c', 'Bo'), ('Bo', 'd', 'Al'))
TRAIN = (('Al', 'a', 'Bo'), ('Bo', 'b', 'Al'))


class Decisions(unittest.TestCase):
    def test_joint_matching_beats_first_word_and_reverses(self):
        # The best match for a in isolation would take c away from b.
        scores = {('a', 'c'): .8, ('a', 'd'): .7, ('b', 'c'): .9, ('b', 'd'): -.2}
        compare = lambda a, b: scores[a, b]
        for left, right, expected in [('ab', 'cd', True), ('ab', 'dc', False),
                                      ('ba', 'cd', False), ('ba', 'dc', True)]:
            self.assertIs(align(tuple(left), tuple(right), compare), expected)
        for value, expected in [(0., None), (-1e-10, None), (1e-10, None),
                                (1.01e-10, False), (-1.01e-10, True)]:
            self.assertIs(align('ab', 'cd', lambda a, b: value if (a, b) == ('a', 'c') else 0.),
                          expected)
        for l, r in [('aa', 'bc'), ('ab', 'cc'), ('ab', 'c'), ('abc', 'de')]:
            with self.assertRaises(ValueError):
                align(l, r, compare)
        for bad in (np.nan, np.inf):
            with self.assertRaises(ValueError):
                align('ab', 'cd', lambda a, b: bad if a == 'a' and b == 'c' else 0.)

    def test_five_bits_with_independent_labels_and_unfilled_entries(self):
        rows = []
        expected = np.zeros((32, 4), dtype='<u4')
        for hit, other, neg, query in product((False, True), repeat=4):
            rules = (('Al', 'a', 'Bo', neg), ('Bo', 'b', 'Al', not neg))
            facts = (('Al', 'a', 'Bo') if hit else ('Bo', 'a', 'Al'),
                     ('Bo', 'b', 'Al') if other else ('Al', 'b', 'Bo'))
            index = hit + 2*other + 4*neg + 8*(not neg) + 16*query
            label = (index*3 + index//4 + 1) % 4
            rows.extend([(rules, facts, query, label), (rules, facts[::-1], query, label)])
            expected[index, label] = 2
        learned = fit(rows)
        np.testing.assert_array_equal(learned, expected)
        self.assertEqual(learned.dtype, np.dtype('<u4'))
        for rules, facts, query, label in rows:
            self.assertEqual(answer(learned, rules, facts, query, facts[0][1] == 'b'), label)
            self.assertIsNone(answer(learned, rules, facts, query, None))
        self.assertIsNone(answer(fit([]), RULES, TRAIN, False, False))
        votes = fit([(RULES, TRAIN, False, 2)]*11 + [(RULES, TRAIN, False, 3)])
        self.assertIsNone(answer(votes, RULES, TRAIN, False, False))

    def test_invalid_training_cannot_enter_counts(self):
        strangers = (RULES[0], ('Cy', 'b', 'De', True))
        bad = [(RULES, OBS, False, 1), (RULES, TRAIN, 0, 1),
               (RULES, (TRAIN[0], ('Al', 'b', 'Cy')), False, 2),
               (strangers, tuple(row[:3] for row in strangers), True, 0)]
        bad.extend((RULES, TRAIN, False, label) for label in (-1, 4, True, 1.))
        for row in bad:
            with self.subTest(row=row), self.assertRaises(ValueError):
                fit([row])


class SmallFront:
    """Sparse ranks in descending insertion order. 'bc' outranks 'ab'."""
    def __init__(self):
        tokens = [c.encode() for c in string.ascii_lowercase] + [b'bc', b'ab']
        self.ranks = dict(reversed([(word, i*7 + 4) for i, word in enumerate(tokens)]))
        rng = np.random.default_rng(11)
        self.perm = rng.permutation(2048)
        self.signs = rng.choice([-1., 1.], 2048)
        self.rows = {}
        for word, idx in self.ranks.items():
            row = np.zeros(2048, np.float32)
            if word in (b'a', b'c', b'b', b'd', b'e', b'f', b'bc'):
                slot = 8 if word in (b'b', b'd', b'e', b'f', b'bc') else 0
                row[self.perm[slot]] = self.signs[slot] * (254 if word == b'bc' else 127)
            else:
                row[:] = (np.arange(2048)*idx % 31) - 15
            self.rows[idx] = row
        self.reads = []

    def embeddings(self, ids):
        self.reads.extend(ids)
        return np.stack([self.rows[i] for i in ids])


class Compression(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'compact.dc'
        self.front = SmallFront()
        self.counts = fit([(RULES, TRAIN, False, 3)])
        self.raw = compress(self.front, self.counts)

    def load(self, raw, pin=None):
        self.path.write_bytes(raw)
        return Binding.load(self.path, pin or sha256(raw).hexdigest())

    def test_scalar_projection_quantizer_rank_and_reload(self):
        self.assertEqual(self.front.reads, sorted(self.front.ranks.values()))
        self.assertEqual(self.raw, compress(self.front, self.counts))
        held = self.load(self.raw)
        self.path.unlink()
        self.counts.fill(0)
        self.assertEqual(held.counts[9, 3], 1)
        for array in (held.counts, held.table, held.scales):
            self.assertFalse(array.flags.writeable)
        for i, (word, idx) in enumerate(sorted(self.front.ranks.items(), key=lambda p: p[1])):
            self.assertEqual(held.ranks[word], i)
            sums = [0]*256
            row = self.front.rows[idx]
            for j, coord in enumerate(self.front.perm):
                sums[j//8] += int(row[coord]) * int(self.front.signs[j])
            scale = np.float32(max(map(abs, sums))/127 or 1)
            self.assertEqual(held.scales[i], scale)
            codes = [round(float(np.float32(x)/scale)) for x in sums]
            np.testing.assert_array_equal(held.table[i], codes)
        # abc merges to [a,bc]. Distinct row scales must survive before pooling.
        expected = np.zeros(256)
        expected[:2] = [1., 2.]
        np.testing.assert_allclose(held.vector('abc'), expected/np.sqrt(5), atol=1e-14, rtol=0.)
        for word in ('', 'a b', 'A', 'a'*65):
            with self.assertRaises(ValueError):
                held.vector(word)

    def test_last_row_across_chunk_boundary(self):
        front = SmallFront()
        for a, b in product(string.ascii_lowercase, repeat=2):
            token = (a + b).encode()
            if token not in front.ranks:
                idx = 1000 + len(front.ranks)
                front.ranks[token] = idx
                front.rows[idx] = front.rows[front.ranks[b'a']]
            if len(front.ranks) == 513:
                break
        front.rows[idx] = -front.rows[front.ranks[b'b']]
        raw = compress(front, self.counts)
        self.assertEqual(front.reads, sorted(front.ranks.values()))
        held = self.load(raw)
        self.assertEqual(held.ranks[token], 512)
        np.testing.assert_array_equal(held.vector(token.decode()), -held.vector('b'))

    def test_detached_prediction_reversal_tie_and_missing_class(self):
        held = self.load(self.raw)
        del self.front
        self.path.unlink()
        self.assertEqual(held.predict(RULES, OBS, False), 3)
        self.assertEqual(held.predict(RULES, OBS[::-1], False), 3)
        self.assertIsNone(held.predict(RULES, OBS, True))
        tied = (('Al', 'e', 'Bo'), ('Bo', 'f', 'Al'))
        self.assertIsNone(held.predict(RULES, tied, False))

    def test_reject_bad_front_before_export(self):
        for action in ('nan', 'rank', 'alphabet', 'width'):
            front = SmallFront()
            if action == 'nan':
                front.rows[4][3] = np.nan
            elif action == 'rank':
                front.ranks[b'a'] = front.ranks[b'b']
            elif action == 'alphabet':
                del front.ranks[b'z']
            else:
                front.rows = {k: row[:1] for k, row in front.rows.items()}
            with self.subTest(action=action), self.assertRaises(ValueError):
                compress(front, self.counts)
        with self.assertRaises(ValueError):
            compress(self.front, np.zeros_like(self.counts))

    def test_digest_and_format_are_distinct_checks(self):
        raw = self.raw
        tampered = raw[:-1] + bytes([raw[-1] ^ 1])
        with self.assertRaises(ValueError):
            self.load(tampered, sha256(raw).hexdigest())
        first = 4 + int.from_bytes(raw[:4], 'little')
        scales = first + 512
        codes = scales + 4*len(self.front.ranks)
        for bad in (raw[:-1], raw + b'!', raw.replace(b'11dc-1', b'11dc-9'),
                    raw.replace(b'"z"', b'"a"'), raw[:first] + bytes(512) + raw[scales:],
                    raw[:scales] + bytes(4) + raw[scales+4:],
                    raw[:scales] + np.array([np.nan], '<f4').tobytes() + raw[scales+4:],
                    raw[:codes] + bytes([128]) + raw[codes+1:]):
            self.assertNotEqual(bad, raw)
            with self.assertRaises(ValueError):
                self.load(bad)
