"""KN checks with hand-computable effects, line history and the isolated command."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from vibeweights import deploy11jv as io
from vibeweights import transfer11jv as jv
from vibeweights import transfer11kn as kn

SCRIPTS = Path(__file__).resolve().parents[1]/'scripts'


class Transfer(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.axes = np.eye(8, 2048, dtype=np.int64)*32768
        own = self.axes[:2].copy()
        fold = own.copy()
        fold[0, [0, 3]] = [26214, 19661]
        self.good = own[0].copy()
        self.good[[0, 2]] = [26214, 19661]
        self.a = np.stack([self.good, self.axes[4]])
        self.b = np.stack([self.axes[5], self.good, self.axes[6]])
        # Class b wins until adding one whole row. Double strength also works.
        exam = self.axes[1:2]//128 + self.axes[2:3]//40
        self.local = kn.Local(['a', 'b'], own, 'synthetic', ((fold, exam, np.array([0])),))
        for name, bank in [('A', self.a), ('B', self.b), ('C', self.axes[4:])]:
            (self.root/name).write_bytes(jv.source(bank))

    def test_self_copy_cannot_displace_a_fold_proposal(self):
        head, report = kn.project(self.local, {'A': self.a})
        also, log = kn.project(self.local, {'A': self.a, 'B': self.local.own[[0, 0]]})
        self.assertEqual(log['copies'], 1)
        self.assertEqual(log['self_copies'], 1)
        self.assertEqual(report['proposals'], log['proposals'])
        np.testing.assert_array_equal(head, also)

    def test_effects_tie_break_and_harm(self):
        head, report = kn.project(self.local, {'A': self.a})
        entry, = report['proposals']
        self.assertEqual(entry['effects'], [[0, 0], [0, 0], [0, 0], [1, 0], [1, 0]])
        self.assertEqual(entry['quarters'], 4)
        ref = self.local.own[0]+self.good
        np.testing.assert_array_equal(head[0], np.rint(32768*ref/np.sqrt(ref @ ref)))
        np.testing.assert_array_equal(head[1], self.local.own[1])
        fold, x, _ = self.local.folds[0]
        harm = kn.Local(['a', 'b'], self.local.own, 'other', ((fold, x, np.array([1])),))
        head, report = kn.project(harm, {'A': self.a})
        self.assertEqual(report['proposals'][0]['effects'][-1], [0, 1])
        np.testing.assert_array_equal(head, self.local.own)

    def test_order_multiplicity_and_similar_rows(self):
        original, _ = kn.project(self.local, {'A': self.a})
        first, report = kn.project(self.local, {'B': self.b, 'A': self.a})
        second, other = kn.project(self.local, {'A': self.a[::-1], 'B': self.b[::-1]})
        self.assertEqual(report, other)
        self.assertEqual(report['proposals'][0]['owners'], ['A', 'B'])
        self.assertEqual((report['distinct'], report['copies']), (4, 1))
        np.testing.assert_array_equal(first, original)
        np.testing.assert_array_equal(second, original)
        twin = self.good.copy()
        twin[5] = 1
        tied, data = kn.project(self.local, {'T': np.stack([self.good, twin])})
        self.assertEqual((data['copies'], data['proposals']), (0, []))
        np.testing.assert_array_equal(tied, self.local.own)
        single, report = kn.project(self.local, {'S': np.stack([self.good]*2)})
        self.assertEqual(report['proposals'][0]['owners'], ['S'])
        np.testing.assert_array_equal(single, original)

    def test_only_one_distinct_row_and_two_equal_targets(self):
        row = self.axes[0].copy()
        row[:2] = 23170
        head, data = kn.project(self.local, {'A': np.stack([row]*2)})
        self.assertEqual(data['distinct'], 1)
        self.assertEqual(data['proposals'], [])
        np.testing.assert_array_equal(head, self.local.own)

    def test_supersede_restore_and_clean_build(self):
        initial = kn.Revision.init(self.local)

        def put(s, line, source, restore=False):
            prior = s.status().get(line, {'token': 'new'})['token']
            return s.put(line, prior, self.root/source, lab_partial=True, restore=restore)

        a = put(initial, 'one', 'A')
        both = put(a, 'two', 'B')
        changed = put(both, 'one', 'C')
        for i, s in enumerate((a, both, changed)):
            s.compile(self.local, self.root/str(i), lab_partial=True)
            self.assertEqual((self.root/str(i)/"head.jo").read_bytes(), (self.root/"0/head.jo").read_bytes())
        with self.assertRaises(ValueError):
            put(changed, 'one', 'A')
        restored = put(changed, 'one', 'A', True)
        with self.assertRaises(ValueError):
            restored.drop('one', a.status()['one']['token'])
        only = restored.drop('one', restored.status()['one']['token'])
        actual = only.compile(self.local, self.root/'head', lab_partial=True)
        expected = put(initial, 'two', 'B').compile(self.local, self.root/'clean', lab_partial=True)
        self.assertEqual(actual, expected)
        self.assertEqual(actual['proposals'][0]['owners'], ['two'])
        self.assertEqual((self.root/'head/head.jo').read_bytes(), (self.root/'clean/head.jo').read_bytes())
        none = only.drop('two', only.status()['two']['token'])
        none.compile(self.local, self.root/'local', lab_partial=True)
        np.testing.assert_array_equal(io.load(self.root/'local')[0], self.local.own)

    def test_resealed_archive_bad_predecessor_and_corrupt_packet(self):
        init = kn.Revision.init(self.local)
        rev = init.put('A', 'new', self.root/'A', lab_partial=True)
        for label, prior, source, lab in [('A', 'new', 'B', True), ('other', 'new', 'A', True),
                                          ('local', 'new', 'B', True), ('A', 'new', 'A', 1)]:
            with self.assertRaises(ValueError):
                rev.put(label, prior, self.root/source, lab_partial=lab)
        (self.root/'A').write_bytes(jv.source(self.a)[:-1])
        with self.assertRaises(ValueError):
            init.put('A', 'new', self.root/'A', lab_partial=True)
        for key in ('events', 'sources'):
            data = io.unseal(rev.blob, kn.FORMAT)
            data[key].clear()
            with self.assertRaises(ValueError):
                kn.Revision(io.seal(kn.FORMAT, data))
        with self.assertRaises(ValueError):
            rev.compile(self.local, self.root/'denied', lab_partial=False)
        self.assertFalse((self.root/'denied').exists())

    def test_modified_fold_cannot_reuse_bound_lesson_id(self):
        rev = kn.Revision.init(self.local).put('A', 'new', self.root/'A', lab_partial=True)
        self.local.folds[0][2][0] = 1
        with self.assertRaises(ValueError):
            rev.compile(self.local, self.root/'stale', lab_partial=True)
        self.assertFalse((self.root/'stale').exists())

    def test_cli_and_detached_answers(self):
        def run(*args, expected=0, script=SCRIPTS/'transfer11kn.py'):
            p = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', script, *args],
                               cwd=self.root, timeout=30, capture_output=True)
            self.assertEqual(p.returncode, expected, p.stderr)
            return p.stdout

        examples = {'a': ['red sun', 'red apple', 'blue grape grape'],
                    'b': ['blue salt', 'blue ink', 'blue fog']}
        lessons = [io.wire(dict(label=k, text=t))+b'\n' for k, texts in examples.items() for t in texts]
        raw = np.stack([io.encode(w) for w in ('red grape', 'cloud', 'wind')])
        bank = np.rint(32768*raw/np.linalg.norm(raw, axis=1, keepdims=True)).astype(np.int64)
        (self.root/'B').write_bytes(jv.source(bank))
        train = self.root/'lessons'
        train.write_bytes(b''.join(lessons))
        run('init', 'lessons', 's0')
        train.write_bytes(b''.join(reversed(lessons)))
        run('init', 'lessons', 'r0')
        self.assertEqual((self.root/'s0').read_bytes(), (self.root/'r0').read_bytes())
        run('put', 's0', 'sender', 'new', 'B', 'no', expected=2)
        run('put', 's0', 'sender', 'new', 'B', 's1', '--lab-partial')
        prior = json.loads(run('status', 's1'))['sender']['token']
        active = json.loads(run('compile', 's1', 'lessons', 'live', '--lab-partial'))
        self.assertEqual(active['proposals'][0]['quarters'], 4)
        run('drop', 's1', 'sender', prior, 's0', expected=1)
        run('drop', 's1', 'sender', prior, 's2')
        run('compile', 's2', 'lessons', 'head', '--lab-partial')
        (self.root/'query').write_bytes(b'{"text":"red ink fog"}\n')
        self.assertEqual(run('live', 'query', script=io.__file__), b'{"label":"a"}\n')
        self.assertEqual(run('head', 'query', script=io.__file__), b'{"label":"b"}\n')
        train.write_bytes(b''.join(lessons[1:]))
        run('compile', 's2', 'lessons', 'no', '--lab-partial', expected=1)
        train.write_bytes(b''.join(lessons[2:]))
        run('init', 'lessons', 'no', expected=1)
        self.assertFalse((self.root/'no').exists())


if __name__ == '__main__':
    unittest.main()
