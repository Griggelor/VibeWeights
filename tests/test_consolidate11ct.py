"""CT entry point with local byte fixtures, the real Environment and a fresh CLI."""
import base64
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import consolidate11ct as lab


ALPHABET = ' ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
TOPICS = ('temperature', 'speed', 'size', 'volume')


def reader(values=(0, 0, 0, 0)):
    table = np.tile(np.array(values, '<f4'), (len(ALPHABET), 1))
    return lab.ct.LexicalHeads(TOPICS, list(ALPHABET), table)


class Consolidation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_silence_must_not_hide_fault_or_rejected_proposal(self):
        pretend = lab.Signal('lab', 'ct.temperature', (1,))
        for kwargs in (dict(side_effect=RuntimeError('lost readout')), dict(return_value=(pretend,))):
            with self.subTest(kwargs=kwargs), patch.object(lab.ct.LexicalExpert, 'forward', **kwargs):
                with self.assertRaises(ArithmeticError):
                    lab.evaluate(reader())
        with patch.object(lab.ct.LexicalExpert, 'relevant', return_value=False):
            with self.assertRaises(ArithmeticError):
                lab.evaluate(reader())

    def test_real_environment_release_and_fixed_signed_order(self):
        model = reader((1, -1, 0, 1))
        actual = []
        original = lab.ct.LexicalExpert.forward

        def trace(expert, snapshot):
            actual.append((expert.topic, bytes(snapshot[0].values).decode()))
            return original(expert, snapshot)

        with patch.object(lab.ct.LexicalExpert, 'forward', trace):
            result = lab.evaluate(model)
        self.assertEqual(len(actual), 88)
        self.assertEqual([x[0] for x in actual], [t for t in TOPICS for _ in range(22)])
        self.assertEqual(actual[0], ('temperature', 'cold'))
        self.assertEqual(actual[14], ('temperature', 'frosty'))
        self.assertEqual(actual[-1], ('volume', 'earsplitting'))
        self.assertEqual(result['hits'], dict(fit=12, known=9, fresh=12))
        expected = bytes([1]*22 + [255]*22 + [0]*22 + [1]*22)
        self.assertEqual(result['votes'], sha256(expected).hexdigest())
        self.assertEqual(result['logic']['words']['ties'], 8)
        self.assertEqual(result['logic']['words']['hits'], 12)
        with self.assertRaisesRegex(ArithmeticError, 'decision changed'):
            lab.evaluate(model, (lambda w: np.ones(2048), np.zeros((4, 2048))))

    def test_fit_never_calls_encoder_on_holdouts(self):
        training = (
            'cold chilly freezing icy hot warm boiling scorching '
            'slow sluggish gradual leisurely fast quick rapid swift '
            'tiny small little miniature large big huge giant '
            'quiet soft silent faint loud noisy booming deafening'
        ).split()
        calls = []

        def embed(w):
            i = training.index(w)
            calls.append(w)
            x = np.zeros(2048, np.float32)
            x[i // 8] = (1 if i % 8 >= 4 else -1) * (i+1)
            return x

        np.testing.assert_array_equal(lab._fit(embed), 2*np.eye(4, 2048))
        self.assertEqual(calls, training)

    def _cli(self, *args):
        # Isolated interpreter, explicit local source roots, no installed project.
        boot = """
import runpy, sys
from pathlib import Path
root = Path(sys.argv.pop(1))
sys.path[:0] = [str(root/'src'), str(root/'scripts')]
runpy.run_path(str(root/'scripts'/'consolidate11ct.py'), run_name='__main__')
"""
        return subprocess.run([sys.executable, '-I', '-c', boot, str(ROOT), '--out', '.', *args],
                              cwd=self.root, timeout=30, text=True, capture_output=True)

    def test_cli_restart_without_donor_and_tamper_rejection(self):
        model = reader((1, -1, 0, 1))
        raw = model.pack()
        digest = sha256(raw).hexdigest()
        package = self.root/'lexical.vw'
        package.write_bytes(raw)
        report = dict(family='r2', revision=lab.cr.R2, digest=digest, detached=lab.evaluate(model))
        log = self.root/'report.json'
        log.write_text(json.dumps(report), encoding='utf-8')
        ok = self._cli('--replay', '--digest', digest)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertEqual(ok.stdout.strip(), 'VWRESULT replay ' + report['detached']['votes'])
        word = ('--topic', 'speed', '--word', 'hurried')
        single = self._cli(*word, '--digest', digest)
        self.assertEqual(single.returncode, 0, single.stderr)
        self.assertEqual(json.loads(single.stdout), dict(topic='speed', word='hurried', pole=-1))
        for args in [('--replay', '--digest', '0'*64), (*word, '--digest', '0'*64), word]:
            with self.subTest(args=args):
                rejected = self._cli(*args)
                self.assertNotEqual(rejected.returncode, 0)
                self.assertNotIn('VWRESULT', rejected.stdout)
        report['detached']['hits']['fresh'] += 1
        log.write_text(json.dumps(report), encoding='utf-8')
        drift = self._cli('--replay')
        self.assertNotEqual(drift.returncode, 0)
        self.assertIn('replay changed', drift.stderr)
        package.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
        damaged = self._cli('--replay')
        self.assertNotEqual(damaged.returncode, 0)
        self.assertIn('bad lexical package', damaged.stderr)

    def test_cli_build_cannot_mix_source_and_output(self):
        rejected = self._cli('--model-dir', '.')
        self.assertNotEqual(rejected.returncode, 0)
        self.assertIn('output must be outside source', rejected.stderr)
        self.assertFalse(list(self.root.iterdir()))

    def test_build_real_word_projection_and_mock_block_work(self):
        # Real local files, ranks, W8 projection and bank. Only the 40 MLPs are
        # replaced. Selected routes deliberately include one zero-weight expert.
        cr = lab.cr
        source = self.root/'source'
        source.mkdir()

        def write(path, arrays):
            header, data = {}, bytearray()
            for name, (kind, array) in arrays.items():
                start = len(data)
                data.extend(array.tobytes())
                header[name] = dict(dtype=kind, shape=array.shape, data_offsets=[start, len(data)])
            raw = json.dumps(header).encode()
            path.write_bytes(len(raw).to_bytes(8, 'little') + raw + data)

        for name in (cr.FIRST, cr.SECOND):
            write(source/name, {name: ('U8', np.zeros(1, 'u1'))})
        rng = np.random.default_rng(692)
        write(source/cr.BACKBONE, {
            cr.EMBED+'.weight': ('U32', rng.integers(0, 256, (53, 2048), 'u1').view('<u4')),
            cr.EMBED+'.scales': ('BF16', np.full((53, 32), 0x3f80, '<u2')),
            cr.EMBED+'.biases': ('BF16', np.full((53, 32), 0xc300, '<u2')),
        })
        (source/cr.TOKENIZER).write_bytes(b''.join(
            base64.b64encode(c.encode()) + b' ' + str(i).encode() + b'\n'
            for i, c in enumerate(ALPHABET)))
        cfg = dict(hidden_size=2048, num_experts_per_tok=8, num_experts=256, norm_topk_prob=True)
        meta = dict(format='fixture', moe_bits=4, spec={}, layers={f'L{i:02d}': {} for i in range(40)})
        (source/cr.CONFIG).write_text(json.dumps(dict(text_config=cfg, quantization={})))
        (source/cr.META).write_text(json.dumps(meta))
        hashes = {p.name: sha256(p.read_bytes()).hexdigest() for p in source.iterdir()}
        calls = []

        class FakeLayer:
            def __init__(self, tensors, recipe):
                self.layer = recipe['layer']

            def forward(self, x, *, norm_topk_prob):
                calls.append((self.layer, x.shape, norm_topk_prob))
                return np.zeros_like(x), SimpleNamespace(indices=np.array([[7, 9]]),
                                                       scores=np.array([[1., 0.]]),
                                                       experts_executed=(7,))

        out = self.root/'out'
        with patch.dict(cr.DIGESTS, hashes), patch.object(cr, 'Layer', FakeLayer), redirect_stdout(io.StringIO()):
            result = lab.build(source, out)
            self.assertEqual(result['digest'], sha256((out/'lexical.vw').read_bytes()).hexdigest())
            self.assertEqual(calls, [(i, (88, 2048), True) for i in range(40)])
            self.assertEqual(result['distinct_experts'], [1]*40)
            self.assertEqual(result['projection']['tokens'], 53)
            for n in (cr.CONFIG, cr.META, cr.FIRST, cr.SECOND):
                (source/n).unlink()
            minimal = lab.heads_only(source, self.root/'minimal')
            for key in ('digest', 'outputs', 'detached', 'projection', 'package_bytes'):
                self.assertEqual(minimal[key], result[key])
            self.assertEqual(len(calls), 40)
            self.assertEqual(result['study']['candidates'], 81)
            self.assertEqual(result['alternative_logic']['vote'], result['detached']['logic']['paths']['model'])
            with self.assertRaises(FileExistsError):
                lab.build(source, out)
