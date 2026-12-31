"""Rectangular JV transfer invariants, independent directions and offline CLI."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from vibeweights import deploy11jv as io
from vibeweights import transfer11jv as jv
from vibeweights import unequal11kf as kf

SCRIPTS = Path(__file__).resolve().parents[1]/'scripts'


def direction(primary, secondary=None):
    v = np.zeros(2048, dtype=np.int64)
    v[primary] = 32768 if secondary is None else 26214
    if secondary is not None:
        v[secondary] = 19661
    return v


class Unequal(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.own = np.stack([direction(i) for i in range(5)])
        self.names = list('abcde')
        self.empty = kf.Receiver(self.names, self.own, (self.own, self.own), [True]*5, {})
        self.small = np.stack([direction(0, 10), direction(2, 11)])
        self.large = np.stack([direction(0, 10), direction(1, 13)]+[direction(k) for k in range(20,27)])
        self.save('small', self.small)
        self.save('large', self.large)

    def save(self, name, rows):
        (self.root/name).write_bytes(jv.source(rows))

    def add(self, state, name):
        return state.add(self.root/name, lab_partial=True)

    def test_partial_copies_canonical_order_withdrawal(self):
        left = self.add(self.empty, 'small')
        right = self.add(self.empty, 'large')
        both = self.add(left, 'large')
        reversed_order = self.add(right, 'small')
        self.assertEqual(both.data(), reversed_order.data())
        combined, log = both.project()
        self.assertEqual(log['copies'], 1)
        self.assertEqual(log['products'], 165)
        expected = self.own.copy()
        for i, j in [(0,10), (1,13), (2,11)]:
            # One own vote plus exactly one foreign direction.
            raw = self.own[i]+direction(i, j)
            expected[i] = np.rint(32768*raw/np.sqrt(raw@raw))
        np.testing.assert_array_equal(combined, expected)
        np.testing.assert_array_equal(reversed_order.project()[0], combined)
        for key, survivor, changed in [(jv.identity(self.small),right,2), (jv.identity(self.large),left,1)]:
            withdrawn = both.drop(key)
            np.testing.assert_array_equal(withdrawn.project()[0], survivor.project()[0])
            delta = np.flatnonzero(np.any(withdrawn.project()[0] != combined, axis=1))
            self.assertEqual(delta.tolist(), [changed])
            self.assertEqual(withdrawn.drop(next(iter(survivor.sources))).data(), self.empty.data())

    def test_canonical_permutation_and_own_copies(self):
        path = self.root/'raw'
        path.write_bytes(io.seal(jv.SOURCE, jv.payload(self.small[::-1], anonymous=False)))
        state = self.add(self.empty, 'raw')
        self.assertEqual(state.data(), self.add(self.empty, 'small').data())
        with self.assertRaises(ValueError):
            self.add(state, 'small')
        self.save('mine', self.own[::-1])
        with self.assertRaises(ValueError):
            self.add(state, 'mine')
        self.save('copied', self.own[:2])
        result, record = self.add(self.empty, 'copied').project()
        self.assertEqual(record['copies'], 2)
        np.testing.assert_array_equal(result, self.own)

    def test_similar_rows_ties_and_exact_cutoff(self):
        tied = np.stack([direction(0, 8), direction(0, 9)])
        self.assertEqual(kf.mutual(self.own, tied, 0).tolist(), [-1]*5)
        boundary = 32768*26214
        self.assertEqual(kf.mutual(self.own, self.small, boundary).tolist(), [-1]*5)
        self.assertEqual(kf.mutual(self.own, self.small, boundary-1).tolist(), [0,-1,1,-1,-1])
        np.testing.assert_array_equal(kf.mutual(self.small, self.own, boundary-1), [0,2])
        # Two own rows equally plausible for the same donor.
        ambiguous = self.own.copy()
        ambiguous[4] = ambiguous[0]
        self.assertEqual(kf.mutual(ambiguous, self.small, 0).tolist(), [-1,-1,1,-1,-1])

    def test_sparse_own_and_disagreeing_halves(self):
        for eligible, active in [([False]*5, []), ([True]+[False]*4, []),
                                 ([True,True,False,True,True], [0])]:
            local = kf.Receiver(self.names, self.own, (self.own, self.own), eligible, {})
            out, _ = self.add(local, 'small').project()
            self.assertEqual(np.flatnonzero((out!=self.own).any(axis=1)).tolist(), active)
        second = self.own.copy()
        second[0] = direction(16)
        local = kf.Receiver(self.names, self.own, (self.own, second), [True]*5, {})
        out, _ = self.add(local, 'small').project()
        self.assertEqual(np.flatnonzero((out!=self.own).any(axis=1)).tolist(), [2])

    def test_negative_and_resealed_inputs(self):
        state = self.add(self.empty, 'small')
        with self.assertRaises(ValueError):
            state.drop('unknown')
        with self.assertRaises(ValueError):
            state.add(self.root/'large', lab_partial=1)
        with self.assertRaises(ValueError):
            state.compile(self.root/'no', lab_partial=False)
        self.assertFalse((self.root/'no').exists())
        for field in ('sources', 'halves', 'eligible', 'names'):
            data = state.data()
            data[field] = dict(sources={'x': next(iter(data['sources'].values()))},
                               halves=data['halves'][:1], eligible=[1]*5, names=['a','b'])[field]
            path = self.root/'state'
            path.write_bytes(io.seal(kf.FORMAT, data))
            with self.subTest(field=field), self.assertRaises(ValueError):
                kf.Receiver.load(path)

    def test_cli_five_classes_unequal_support_and_withdrawal(self):
        def run(script, *args, expected=0):
            proc = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', SCRIPTS/script, *args],
                                  cwd=self.root, timeout=30, capture_output=True)
            self.assertEqual(proc.returncode, expected, proc.stderr)
            return proc.stdout.strip()

        def joint(*args, expected=0):
            return run('unequal11kf.py', *args, expected=expected)

        def transfer(*args):
            return run('transfer11jv.py', *args)

        words = ['red', 'blue', 'green', 'silver', 'white', 'car', 'tree', 'house', 'boat', 'book']
        examples = [dict(text=word+' '+suffix, label=str(k))
                    for k, word in enumerate(words[:5])
                    for suffix in ('saturn', 'jupiter', 'mars')[:1 if k==4 else 2+k%2]]
        path = self.root/'local'
        path.write_bytes(b''.join(io.wire(row)+b'\n' for row in examples))
        joint('train', 'local', 'base')
        path.write_bytes(b''.join(io.wire(row)+b'\n' for row in reversed(examples)))
        joint('train', 'local', 'reversed')
        self.assertEqual((self.root/'base').read_bytes(), (self.root/'reversed').read_bytes())
        transfer('train', 'local', 'native')
        transfer('compile', 'native', 'reference')
        keys = []
        for name, ids in [('A',[0,5]), ('B',[1,2,3,4,5,6,7,8,9])]:
            inputs = self.root/(name+'.jsonl')
            inputs.write_bytes(b''.join(io.wire(dict(text=words[i], label=str(i)))+b'\n' for i in ids))
            transfer('train', inputs, name)
            keys.append(transfer('export', name, name+'.jv').decode())
        joint('add', 'base', 'A.jv', 'no', expected=2)
        joint('add', 'base', 'A.jv', 'one', '--lab-partial')
        joint('add', 'one', 'B.jv', 'both', '--lab-partial')
        joint('compile', 'both', 'no', expected=2)
        joint('drop', 'both', 'wrong', 'no', expected=1)
        self.assertFalse((self.root/'no').exists())
        result = joint('compile', 'both', 'head', '--lab-partial')
        self.assertEqual(result, joint('status', 'both'))
        links = json.loads(result)['links']
        self.assertEqual(set(links), set(keys))
        self.assertTrue(all(v[-1]==-1 for v in links.values()))
        self.assertTrue(any(slot>=0 for values in links.values() for slot in values), result)
        self.assertNotEqual((self.root/'head/head.jo').read_bytes(),
                            (self.root/'reference/head.jo').read_bytes())
        (self.root/'queries').write_bytes(b'{"text":"red"}\n{"text":"blue"}\n')
        self.assertEqual(transfer('predict', 'head', 'queries').splitlines(),
                         [b'{"label":"0"}', b'{"label":"1"}'])
        joint('drop', 'both', keys[1], 'single')
        joint('drop', 'single', keys[0], 'empty')
        self.assertEqual((self.root/'one').read_bytes(), (self.root/'single').read_bytes())
        self.assertEqual((self.root/'empty').read_bytes(), (self.root/'base').read_bytes())
        joint('compile', 'empty', 'clean', '--lab-partial')
        for path in ('head.jo', 'labels.json'):
            self.assertEqual((self.root/'clean'/path).read_bytes(), (self.root/'reference'/path).read_bytes())

    def test_regression_diagnostic_uses_only_eligible_classes(self):
        path = self.root/'train'
        data = [io.wire(dict(label=str(k), text=word+' '+tail))
                for k, word in enumerate(('red', 'blue', 'green'))
                for tail in ('mercury', 'mars', 'jupiter')[:1 if k==2 else 3]]
        path.write_bytes(b'\n'.join(data))
        baseline = kf.Receiver.train(path)
        diagnosed = kf.Receiver.train(path, regression=True)
        self.assertIsNone(baseline.calibration)
        self.assertEqual([x.shape for x in diagnosed.calibration], [(2, 2048), (2, 2048)])
        self.assertEqual(diagnosed.eligible, [True, True, False])
        np.testing.assert_array_equal(baseline.own, diagnosed.own)
        path.write_bytes(b'\n'.join(reversed(data))+b'\n')
        self.assertEqual(diagnosed.data(), kf.Receiver.train(path, regression=True).data())
        diagnosed.save(self.root/'first')
        again = self.add(kf.Receiver.load(self.root/'first'), 'small')
        self.assertEqual(again.drop(jv.identity(self.small)).data(), diagnosed.data())
        invalid = diagnosed.data()
        invalid['calibration'] = invalid['halves']
        (self.root/'bad').write_bytes(io.seal(kf.FORMAT, invalid))
        with self.assertRaises(ValueError):
            kf.Receiver.load(self.root/'bad')
