"""Synthetic local feedback, actual KG and detached inference. No question corpus."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from scripts import feedback11kh as kh
from vibeweights import deploy11jv as io
from vibeweights import transfer11jv as jv

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT/'docs/evidence/pt11/utility11jy/demo_kh.py'
CLI = ROOT/'scripts/feedback11kh.py'


class Feedback(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.old = self.write('initial', [('blue', 'A'), ('red', 'B'), ('blue sky', 'A'), ('red rose', 'B')])
        self.new = self.write('extra', [('cyan', 'A'), ('ruby', 'B'), ('cold', 'A'), ('hot', 'B')])
        self.banks = []
        for source in (self.old, self.new):
            packet = self.root/(source.name+'.jv')
            packet.write_bytes(jv.source(jv.train(source)[1]))
            self.banks.append(packet)

    def write(self, name, pairs):
        target = self.root/name
        target.write_bytes(b''.join(io.wire(dict(text=x, label=k))+b'\n' for x, k in pairs))
        return target

    def cli(self, *args, expected=0):
        proc = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', CLI, *args],
                              cwd=self.root, timeout=60, capture_output=True)
        self.assertEqual(proc.returncode, expected, proc.stderr)
        if expected:
            self.assertEqual(proc.stdout, b'')
            self.assertNotIn(b'Traceback', proc.stderr)
            return proc.stderr
        return json.loads(proc.stdout)

    def test_synthetic_transfer_and_isolated_rollback(self):
        previous = {p.name:p.read_bytes() for p in self.root.iterdir()}
        env = dict(os.environ, TMPDIR=str(self.root), TEMP=str(self.root), TMP=str(self.root))
        output = subprocess.check_output([sys.executable, '-I', '-B', '-W', 'error', DEMO],
                                         cwd=self.root, timeout=180, env=env)
        report = json.loads(output)
        self.assertEqual(report['correct'], dict(A=2, B=3, local=1, pair=4))
        self.assertEqual((report['policy_A'], report['policy_B']), ('half', 'quarter'))
        self.assertEqual((report['new_fixed'], report['new_lost']), (16, 0))
        self.assertEqual(report['changed_rows'], 4)
        self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()}, previous)

    def test_feature_reuse_with_changed_label_or_spelling(self):
        for example in ('BLUE!', 'sky blue', 'Red rose...', 'CYAN'):
            contested = self.write('repeat', [('cyan', 'A'), (example, 'B'), ('jade', 'A'), ('fire', 'B')])
            with self.subTest(example=example), self.assertRaisesRegex(kh.InputError, 'JO'):
                kh.split_lessons(self.old, contested)
        self.assertIn(b'JO', self.cli('initial', 'initial', 'no', '--lab', expected=1))
        self.assertFalse((self.root/'no').exists())

    def test_invalid_lesson_boundaries(self):
        for case in ([], [('ice', 'A')], [('ice', 'A'), ('flame', 'B')],
                     [('ice', 'A'), ('flame', 'B'), ('sea', 'A')],
                     [('ice', 'A'), ('flame', 'C'), ('sea', 'A'), ('fire', 'C')]):
            wrong = self.write('wrong', case)
            with self.subTest(case=case), self.assertRaises(kh.InputError):
                kh.split_lessons(self.old, wrong)
        self.new.write_text('{"label":"private-note","text":"private-text","label":"A"}\n')
        message = self.cli('initial', 'extra', 'no', '--lab', expected=1)
        self.assertNotIn(b'private', message)
        self.assertFalse((self.root/'no').exists())

    def test_lab_flag_and_existing_target(self):
        for flags in ([], ['--la']):
            self.cli('initial', 'extra', 'no', *flags, expected=2)
        with self.assertRaises(kh.InputError):
            kh.build(self.old, self.new, self.root/'no', [], lab=1)
        self.assertFalse((self.root/'no').exists())
        (self.root/'exists').mkdir()
        marker = self.root/'exists/head.jo'
        marker.write_bytes(b'existing')
        self.cli('initial', 'extra', 'exists', '--lab', expected=1)
        self.assertEqual(marker.read_bytes(), b'existing')
        self.assertEqual(list(marker.parent.iterdir()), [marker])

    def test_copy_and_packet_boundaries(self):
        reordered = self.root/'reordered'
        rows = jv.unpack(io.unseal(self.banks[0].read_bytes(), jv.SOURCE))
        reordered.write_bytes(io.seal(jv.SOURCE, jv.payload(rows[::-1], anonymous=False)))
        self.assertNotEqual(reordered.read_bytes(), self.banks[0].read_bytes())
        key, bank = kh.packages([reordered], 2)
        self.assertEqual(key, [sha256(self.banks[0].read_bytes()).hexdigest()])
        self.assertEqual(bank[0].tolist(), rows.tolist())
        for paths, count in [([self.banks[0], reordered], 2), (self.banks, 3),
                             (self.banks*2, 2), ([self.old], 2)]:
            with self.subTest(paths=paths), self.assertRaises(kh.InputError):
                kh.packages(paths, count)
        broken = self.root/'broken'
        broken.write_bytes(self.banks[0].read_bytes()[:-2])
        self.cli('initial', 'extra', 'no', '--lab', '--source', broken, expected=1)
        self.assertFalse((self.root/'no').exists())

    def test_reject_own_bank_before_after_or_extra(self):
        merged = self.root/'merged'
        merged.write_bytes(self.old.read_bytes()+self.new.read_bytes())
        source = self.root/'own'
        source.write_bytes(jv.source(jv.train(merged)[1]))
        for candidate in [*self.banks, source]:
            with self.subTest(packet=candidate), self.assertRaisesRegex(kh.InputError, 'Kopie'):
                kh.build(self.old, self.new, self.root/'no', [candidate], lab=True)
        self.assertFalse((self.root/'no').exists())
