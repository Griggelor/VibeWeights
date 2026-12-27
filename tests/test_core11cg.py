from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import core11cg as lab
from vibeweights import core11cg as cg


class Core(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = lab.reference()[32800]
        cls.kernel = b64decode(json.loads(lab.EVIDENCE.read_bytes())['kernel32800'], validate=True)
        cls.facts = lab.learn_facts(32800, *lab.private_world(32800))
        cls.model = cg.assimilate(cls.facts, cls.kernel, cls.source, lab.EXAMPLE)

    def test_extract_drops_every_object_and_permutes_axes(self):
        rng = np.random.default_rng(77)
        donor = tuple(rng.normal(size=shape) for shape in cg.SOURCE)
        source = sha256(cg.weights(donor, cg.SOURCE)).hexdigest()
        packet = cg.extract(donor, source)
        a, b, w, d = donor
        self.assertEqual(packet[36:-32], b''.join(v.astype('<f8').tobytes() for v in
                         (a[[50, 48, 51, 49, 53, 52]], b, w[:, [2, 0, 3, 1]], d[[2, 0, 3, 1]])))
        a[:48] *= -1
        with self.assertRaises(ValueError):
            cg.extract(donor, source)
        revised = sha256(cg.weights(donor, cg.SOURCE)).hexdigest()
        self.assertEqual(cg.extract(donor, revised)[36:-32], packet[36:-32])

    def test_saved_kernel_all_transitions_and_private_model(self):
        facts, core = cg.load(self.model, self.source)
        self.assertEqual(cg.weights(facts, cg.FACTS), cg.weights(self.facts, cg.FACTS))
        actual = cg.transition(core, np.tile([1, 3, 0, 2], 2), np.repeat([1, 0], 4))
        self.assertEqual(actual.tolist(), [3, 0, 2, 1, 3, 1, 0, 2])
        for length, (ids, routes) in zip(lab.LENGTHS, lab.queries(32800), strict=True):
            result = cg.predict(self.model, self.source, ids, routes)
            self.assertEqual(result.shape, (1024, length))
            np.testing.assert_array_equal(result, lab.oracle(*lab.private_world(32800), ids, routes))

    def test_reject_wrong_source_version_size_checksum_or_nonfinite(self):
        m = self.model
        for body in (b'CGM2'+m[4:-32], m[:-40], m[:-32]+b'0', m[:36]+np.array([np.nan], '<f8').tobytes()+m[44:-32]):
            with self.assertRaises(ValueError):
                cg.load(body+sha256(body).digest(), self.source)
        for blob, source in ((m[:-1]+bytes([m[-1] ^ 1]), self.source), (m, '0'*64)):
            with self.assertRaises(ValueError):
                cg.load(blob, source)
        with self.assertRaises(ValueError):
            cg.assimilate(self.facts, self.kernel, self.source, '0'*64)
        with self.assertRaises(ValueError):
            cg.assimilate(self.facts, self.kernel, '0'*64, lab.EXAMPLE)

    def test_feedback_and_invalid_queries(self):
        known = (np.arange(32) % 4, np.arange(32) % 2)
        trace = cg.follow(known, [3], [[0, 1, 3, 4]], lambda s, o: (s+2+o) % 4)
        self.assertEqual(trace.tolist(), [[1, 0, 3, 1]])
        for ids, routes in (([-1], [[0]]), ([0], [[32]]), ([0], [[]]), ([2], [[.5]]),
                            ([1, 2], [[0]]), ([0], [1])):
            with self.assertRaises(ValueError):
                cg.predict(self.model, self.source, ids, routes)

    def test_portable_export_and_real_restart(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)/'example'
            cmd = [sys.executable, '-B', lab.__file__, '--example', '--out', folder]
            subprocess.run(cmd, check=True, capture_output=True, timeout=30)
            self.assertEqual((folder/'kernel.cg').read_bytes(), self.kernel)
            blob = (folder/'recipient.cg').read_bytes()
            query = (np.array([0, 22]), np.array([[1, 2, 3], [3, 2, 1]]))
            result = lab.isolated(blob, self.source, [query])
            np.testing.assert_array_equal(result['outputs'][0][1], lab.oracle(*lab.private_world(32800), *query))
            self.assertNotEqual(subprocess.run(cmd, capture_output=True, timeout=30).returncode, 0)
            self.assertEqual((folder/'recipient.cg').read_bytes(), blob)

    def test_saved_example_avoids_rule_training_and_source(self):
        def forbidden(*args, **kwargs):
            raise AssertionError('unexpected rule lesson or reconstruction')

        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)/'portable'
            argv = ['core11cg.py', '--example', '--out', str(folder)]
            with patch.object(sys, 'argv', argv), patch.object(lab, 'teach', forbidden), \
                    patch.object(lab, 'reconstruct', forbidden), patch.object(lab.cb, 'train', forbidden), \
                    patch('builtins.print'):
                lab.main()
            self.assertEqual((folder/'kernel.cg').read_bytes(), self.kernel)

    def test_reject_incomplete_or_impossible_measurements(self):
        rows = json.loads(lab.EVIDENCE.read_bytes())['results']['32800']['rows']
        row = rows[0]
        block = row['scores']['34']
        for bad in ([123456, -4], [-1, 0], [1, 0], [0, 1025], [True, 1], [1]):
            with patch.dict(block, transfer=bad), self.assertRaises(ValueError):
                lab.summary(rows, 32800)
        for key in ('source', 'kernel', 'model', 'rollback'):
            with patch.dict(row, {key: ''}), self.assertRaises(ValueError):
                lab.summary(rows, 32800)
        for target in (row, block, row['scores'], row['cpu_ns']):
            with patch.dict(target, clear=True), self.assertRaises(ValueError):
                lab.summary(rows, 32800)

    def test_evidence_and_effect_gates(self):
        report = json.loads(lab.EVIDENCE.read_bytes())
        sources = lab.reference()
        for base in (32800, 82800):
            rows = report['results'][str(base)]['rows']
            self.assertEqual([r['source'] for r in rows], [sources[base+i] for i in range(10)])
            self.assertTrue(lab.summary(rows, base)['passed'])
            with self.assertRaises(ValueError):
                lab.summary(rows[:9], base)
            rows[0]['retained'] = 63
            rows[1]['transitions'] = 7
            for row in rows:
                row['scores']['34']['transfer'] = [0, 0]
            self.assertFalse(any(lab.summary(rows, base)['criteria'].values()))
