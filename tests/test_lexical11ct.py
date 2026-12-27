"""Independent W8 oracle, compact-rank BPE and real environment release tests."""
import base64
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from vibeweights import lexical11ct as ct, native11cr as cr
from vibeweights.environment import Environment, Limits, Signal


ALPHABET = list(' ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')
SRC = Path(__file__).resolve().parents[1]/'src'


def digest(raw):
    return sha256(raw).hexdigest()


def fixture(root):
    # The first valid multi-letter token ends the first 1024-row block.
    tokens = [b'!'] + [s.encode() for s in ALPHABET]
    tokens += [f'#{i}'.encode() for i in range(len(tokens), 1023)]
    tokens += [b'bc', b'?', b'ab', b' a', b' ab', b'aa', b'a b', b'\xff']
    path = root/cr.TOKENIZER
    path.write_bytes(b''.join(base64.b64encode(tokens[i])+b' '+str(i).encode()+b'\n'
                              for i in reversed(range(len(tokens)))))
    # Generate raw channels before packing. The reference never decodes W8.
    i = np.arange(len(tokens))[:, None]
    j = np.arange(2048)[None, :]
    codes = ((37*i + 19*j + j//4) % 256).astype('u1')
    scales = ((1 + (i + j[:, ::64]//64) % 4) / 8).astype('<f4')
    biases = ((i + j[:, ::64]//64) % 9 - 32).astype('<f4')
    header, data = {}, bytearray()
    for part, kind, array in [('weight', 'U32', codes.view('<u4')),
                              ('scales', 'BF16', scales.view('<u4')),
                              ('biases', 'BF16', biases.view('<u4'))]:
        if kind == 'BF16':
            array = (array >> 16).astype('<u2')
        offset = len(data)
        data.extend(array.tobytes())
        header['language_model.model.embed_tokens.'+part] = dict(
            dtype=kind, shape=array.shape, data_offsets=[offset, len(data)])
    meta = json.dumps(header).encode()
    (root/cr.BACKBONE).write_bytes(len(meta).to_bytes(8, 'little')+meta+data)
    # Dense direction, signed byte-boundary probes, duplicate direction and null.
    w = (np.arange(2048) % 11 - 5).astype(float)
    edge = np.zeros(2048)
    edge[[0, 1, 2, 3, 63, 64, 2047]] = [1, -2, 3, -4, 5, -6, 7]
    heads = dict(dense=w, edge=edge, alias=w.copy(), null=np.zeros(2048))
    ref = {}
    for idx, token in enumerate(tokens):
        if idx in range(1, 54) or token in (b'bc', b'ab', b' a', b' ab', b'aa'):
            row = (codes[idx].astype(float)*np.repeat(scales[idx], 64)
                   + np.repeat(biases[idx], 64))
            ref[token] = np.array([sum(row * h) for h in heads.values()])
    return heads, ref


class Lexical(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_w8_bpe_and_detached_restart(self):
        heads, ref = fixture(self.root)
        pins = {p.name: digest(p.read_bytes()) for p in self.root.iterdir()}
        with patch.dict(cr.DIGESTS, pins):
            with cr.donor_files([self.root/cr.BACKBONE]) as reader:
                lexicon = cr.Lexicon(self.root/cr.TOKENIZER, reader)
                model, audit = ct.project(lexicon, heads)
            self.assertEqual(list(model.ranks), list(ref))
            np.testing.assert_array_equal(model.table, np.stack(list(ref.values())))
            self.assertEqual(audit['entries'], len(ref)*4)
            self.assertEqual(audit['weights'], len(ref)*4*4)
            self.assertEqual(audit['sign_changes'], 0)
            self.assertEqual(audit['relative_error'], 0)
            self.assertEqual(audit['source_rows'], 1031)
            self.assertEqual(model.ranks[b'bc'], 53)
            self.assertEqual(lexicon.ranks[b'bc'], 1023)
            for path in self.root.iterdir():
                path.unlink()
            path = self.root/'portable.ct'
            path.write_bytes(model.pack())
            pin = digest(path.read_bytes())
            self.assertGreater(path.stat().st_size, audit['weights'])
            del lexicon, model, heads
            copy = ct.LexicalHeads.load(path, pin)
            self.assertEqual(copy.pack(), path.read_bytes())
            # Hand-derived merges. bc beats ab. A leading space belongs to its word.
            cases = {'abc': [b'a', b'bc'], ' ab': [b' ab'],
                     ' abc': [b' a', b'bc'], 'abc ab': [b'a', b'bc', b' ab'],
                     'aaaaa': [b'aa', b'aa', b'a'], 'Ab': [b'A', b'b']}
            for text, parts in cases.items():
                target = sum(ref[p] for p in parts) / len(parts)
                np.testing.assert_array_equal(copy.scores(text), target)
                self.assertEqual(copy.predict('edge', text), int(np.sign(target[1])))
                self.assertEqual(copy.predict('null', text), 0)
            expected = int(np.sign((ref[b'a']+ref[b'bc'])[1]))
            self.assertNotEqual(expected, 0)
            goal = ('lab', 'ct.edge')
            live = Environment([ct.LexicalExpert('restored', copy, 'edge')],
                               {goal: lambda snapshot, value: value == (expected,)})
            result = live.run([Signal('lab', 'ct.word', tuple(b'abc'))], goal)
            self.assertEqual((result['status'], result['value']), ('OK', [expected]))
            code = """
import json, sys
sys.path.insert(0,sys.argv[1])
from vibeweights import lexical11ct as ct
ct.DIGESTS.update(json.loads(sys.argv[2]))
model = ct.LexicalHeads.load('portable.ct',sys.argv[3])
print(json.dumps(model.scores('abc ab').tolist()))
"""
            output = subprocess.run([sys.executable, '-I', '-c', code, str(SRC),
                                     json.dumps(pins), pin], check=True, capture_output=True,
                                    cwd=self.root, timeout=20)
            np.testing.assert_array_equal(json.loads(output.stdout), copy.scores('abc ab'))

    def test_direction_and_reader_budget(self):
        heads, _ = fixture(self.root)
        pins = {p.name: digest(p.read_bytes()) for p in self.root.iterdir()}
        with patch.dict(cr.DIGESTS, pins):
            with cr.SafeTensorSet([self.root/cr.BACKBONE], max_bytes=2048) as reader:
                lexicon = cr.Lexicon(self.root/cr.TOKENIZER, reader)
                for bad in ({}, {'x': np.ones(2047)}, {'x': np.full(2048, np.nan)},
                            {str(i): heads['edge'] for i in range(257)}):
                    with self.assertRaises(ValueError):
                        ct.project(lexicon, bad)
                    self.assertEqual(reader.bytes_read, 0)
                with self.assertRaisesRegex(ValueError, 'budget'):
                    ct.project(lexicon, heads)
                self.assertEqual(reader.bytes_read, 0)

    def test_reserved_topic(self):
        with self.assertRaises(ValueError):
            h = ct.LexicalHeads(['word'], ALPHABET, np.ones((53, 1), '<f4'))
            ct.LexicalExpert('loop', h, 'word')

    def test_header_budget_on_export(self):
        with self.assertRaises(ValueError):
            h = ct.LexicalHeads(['x'], ALPHABET+['a'*(8 << 20)], np.ones((54, 1), '<f4'))
            h.pack()

    def test_package_budget_includes_header_and_weights(self):
        h = ct.LexicalHeads(['x'], ALPHABET, np.ones((53, 1), '<f4'))
        raw = h.pack()
        path = self.root/'exact.ct'
        path.write_bytes(raw)
        with patch.object(ct, '_MAX_PACKAGE', len(raw)):
            self.assertEqual(ct.LexicalHeads.load(path, digest(raw)).pack(), raw)
        with patch.object(ct, '_MAX_PACKAGE', len(raw)-1):
            with self.assertRaises(ValueError):
                h.pack()
            with self.assertRaises(ValueError):
                ct.LexicalHeads.load(path, digest(raw))
        heads, _ = fixture(self.root)
        pins = {p.name: digest(p.read_bytes()) for p in self.root.iterdir()}
        with patch.dict(cr.DIGESTS, pins), cr.donor_files([self.root/cr.BACKBONE]) as reader:
            lexicon = cr.Lexicon(self.root/cr.TOKENIZER, reader)
            with patch.object(ct, '_MAX_PACKAGE', 4*58*len(heads)+4):
                with self.assertRaisesRegex(ValueError, 'budget'):
                    ct.project(lexicon, heads)
            self.assertEqual(reader.bytes_read, 0)

    def test_complex_directions_and_duplicate_ranks(self):
        heads, _ = fixture(self.root)
        pins = {p.name: digest(p.read_bytes()) for p in self.root.iterdir()}
        with patch.dict(cr.DIGESTS, pins), cr.donor_files([self.root/cr.BACKBONE]) as reader:
            lexicon = cr.Lexicon(self.root/cr.TOKENIZER, reader)
            with self.subTest(case='imaginary'), self.assertRaises(ValueError):
                ct.project(lexicon, {'x': heads['dense'] + 1j})
            lexicon.ranks[b'a'] = lexicon.ranks[b'b']
            with self.subTest(case='duplicate'), self.assertRaises(ValueError):
                ct.project(lexicon, heads)
            self.assertEqual(reader.bytes_read, 0)

    def test_environment_owns_release(self):
        table = np.zeros((53, 1), '<f4')
        table[ALPHABET.index('a')] = -2
        table[ALPHABET.index('b')] = 2
        model = ct.LexicalHeads(['size'], ALPHABET, table)
        expert = ct.LexicalExpert('lex', model, 'size')
        goal = ('lab', 'ct.size')
        word = Signal('lab', 'ct.word', (97,))
        seen = []

        def accept(snapshot, values):
            seen.append((snapshot, values))
            return values == (-1,)

        env = Environment([expert], {goal: accept})
        r = env.run([word], goal)
        self.assertEqual((r['status'], r['value'], r['steps'], r['faults']), ('OK', [-1], 1, []))
        self.assertEqual(seen, [((word,), (-1,))])
        self.assertEqual(r['trace'], [(0, 'lex', 'PROPOSE', 1)])
        for signal in [Signal('lab', 'ct.word', (97, 98)), Signal('other', 'ct.word', (97,))]:
            r = env.run([signal], goal)
            self.assertEqual((r['status'], r['hypotheses'], r['faults']), ('STAGNATION', [], []))
        rejected = env.run([Signal('lab', 'ct.word', (98,))], goal)
        self.assertEqual(rejected['hypotheses'][0]['values'], (1,))
        self.assertEqual((rejected['status'], rejected['value']), ('STAGNATION', None))
        for limits in (Limits(signals=1), Limits(rounds=1)):
            r = env.run([word], goal, limits=limits)
            self.assertEqual((r['status'], r['value']), ('BUDGET', None))
        for data in ((128,), (97.0,), (-1,), (97,)*129):
            r = env.run([Signal('lab', 'ct.word', data)], goal)
            self.assertEqual(r['faults'], [('lex', 'forward', 'ValueError')])
            self.assertIsNone(r['value'])

    def test_invalid_packages(self):
        blob = ct.LexicalHeads(['a', 'b'], ALPHABET, np.ones((53, 2), '<f4')).pack()
        path = self.root/'broken.ct'
        path.write_bytes(blob)
        with self.assertRaises(ValueError):
            ct.LexicalHeads.load(path, '0'*64)
        for data in (b'', blob[:-1], blob+b'x', blob[:-4]+b'\x00\x00\x80\x7f',
                     blob.replace(ct.R2.encode(), b'0'*len(ct.R2)),
                     blob.replace(b'"a","b"', b'"a","a"'),
                     b'\xff'*4+blob[4:]):
            self.assertNotEqual(data, blob)
            path.write_bytes(data)
            with self.assertRaises(ValueError):
                ct.LexicalHeads.load(path, digest(data))

    def test_boundaries(self):
        table = np.zeros((53, 1), '<f4')
        table[0] = 5e-11
        table[1] = -2e-10
        model = ct.LexicalHeads(['test'], ALPHABET, table)
        table.fill(1)
        self.assertEqual(model.predict('test', ' A'), 0)
        self.assertEqual(model.predict('test', 'A'*128), -1)
        with self.assertRaises(ValueError):
            model.table[0] = 42
        for word in ['', ' ', 'a  b', 'a ', '1', 'A'*129, 'Ä', 'a\n', None]:
            with self.assertRaises(ValueError):
                model.scores(word)
        for names, vocab in [([], ALPHABET), (['x']*2, ALPHABET),
                             (['x'], ALPHABET[1:]), (['x'], ALPHABET+['!']),
                             (['x'], ALPHABET+['a']), ([str(i) for i in range(257)], ALPHABET)]:
            with self.assertRaises(ValueError):
                ct.LexicalHeads(names, vocab, np.zeros((len(vocab), len(names)), '<f4'))
