"""Independent KO probes. Synthetic second cues, real KD, delayed JV reference fits."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from scripts import live11ko as ko
from vibeweights import deploy11jv as io
from vibeweights import transfer11jv as jv


class Guard(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

        def write(name, rows):
            path = self.root/name
            path.write_bytes(b''.join(io.wire(dict(label='privateClass'+str(i), text=text))+b'\n'
                                      for i, text in rows))
            return path

        self.start = write('privateStart', (
            (i, f'elephant{i} plant{i}{j} tree{i}{j} bird{i}{j} bush{i}{j}')
            for i in range(4) for j in range(12)))
        self.sources = []
        for offset in range(2):
            # The second sender associates both cues with a different class.
            teacher = write('sender'+str(offset), (
                (i, ('elephant' if i < 3 else 'walrus') +
                 f'{i} ocean{(i+offset)%4} violet{(i+offset)%4}q gold{i}{j}')
                for i in range(4) for j in range(10)))
            packet = self.root/f'version{offset}'
            packet.write_bytes(jv.source(jv.train(teacher)[1]))
            self.sources.append(packet)
        self.lessons = []
        for t in range(8):
            # Only the sender knows the second cue until lesson 3 is delivered.
            data = ((i, (f'ocean{i}' if t < 3 else f'violet{i}q')+f' cloud{t} wind{j}')
                    for i in range(4) for j in range(2))
            self.lessons.append(write(f'privateLesson{t}', data))

    def reference(self, count):
        target = self.root/'prefix'
        target.write_bytes(self.start.read_bytes()+b''.join(p.read_bytes() for p in self.lessons[:count]))
        return jv.train(target)

    def cli(self, name, *extra):
        cmd = [sys.executable, '-I', '-B', '-W', 'error', ko.__file__,
               self.start, self.root/name, '--lab', '--source', self.sources[0], *extra]
        for path in self.lessons:
            cmd.extend(['--lesson', path])
        result = subprocess.run(cmd, capture_output=True, timeout=60, cwd=self.root)
        for marker in (b'private', b'elephant', b'violet', b'Traceback', str(self.root).encode()):
            self.assertNotIn(marker, result.stdout+result.stderr)
        return result

    def test_conflicting_time_arguments_fail_before_export(self):
        for name, args in [('end', ['--withdraw', '1', '--withdraw=6']),
                           ('delay', ['--lag=2', '--lag', '0']),
                           ('change', ['--source', self.sources[1], '--switch', '1', '--switch=4'])]:
            with self.subTest(field=name):
                result = self.cli(name, *args)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b'')
                self.assertFalse((self.root/name).exists())

    def test_delayed_prefixes_real_predictions_and_repair_accounting(self):
        observed = []
        predict = ko.predict

        def trace(x, w):
            raw = predict(x, w)
            observed.append((w.copy(), raw[0].copy()))
            return raw

        with patch.object(ko, 'predict', side_effect=trace):
            report = ko.run(self.start, self.root/'head', self.sources[:1], self.lessons,
                            lab=True, lag=2, withdraw=6)
        self.assertEqual([r['mode'] for r in report['steps']],
                         ['initial_probe', 'waiting', 'waiting', 'positive', 'positive',
                          'positive', 'withdrawn', 'withdrawn'])
        self.assertEqual(len(observed), 12)
        gold = np.arange(4).repeat(2)
        for step in range(8):
            actual, baseline = observed.pop(0)
            np.testing.assert_array_equal(actual, self.reference(max(0, step-2))[1])
            self.assertEqual(int((baseline == gold).sum()), 2 if step < 6 else 8)
            if step in (0, 3, 4, 5):
                _, aided = observed.pop(0)
                np.testing.assert_array_equal(aided, gold)
        # Probe repairs must be excluded, uses must be counted exactly once.
        self.assertEqual(report['totals'], dict(n=64, correct=46, local=28, checks=32,
                                                uses=24, probes=8, repairs=18, harms=0))
        self.assertEqual(report['tail'], 2)
        self.check_final(self.root/'head')

    def test_harm_arriving_after_withdrawal_stays_in_the_bill(self):
        def run(name):
            result = ko.run(self.start, self.root/name, self.sources[:1], self.lessons,
                            lab=True, lag=2, withdraw=6)
            self.check_final(self.root/name)
            return result
        before = run('before')
        for path in self.lessons[3:6]:
            rows = [json.loads(line) for line in path.read_bytes().splitlines()]
            for row in rows:
                row['label'] = 'privateClass'+str((int(row['label'][-1])+1) % 4)
            path.write_bytes(b''.join(io.wire(row)+b'\n' for row in rows))
        after = run('after')
        # Feedback for 3 arrives after forecasting 5. The remaining two
        # verdicts must count towards measured damage even after withdrawal.
        self.assertEqual(before['steps'], after['steps'])
        self.assertEqual(after['totals'], dict(n=64, correct=6, local=12, checks=32,
                                               uses=24, probes=8, repairs=0, harms=6))

    def check_final(self, folder):
        names, own = self.reference(8)
        head = io.JO['pack'](own)
        self.assertEqual((folder/'head.jo').read_bytes(), head)
        self.assertEqual((folder/'labels.json').read_bytes(), io.manifest(head, names))

    def test_stale_success_does_not_activate_a_changed_sender(self):
        report = self.cli('changed', '--lag', '2', '--withdraw', '6',
                          '--source', self.sources[1], '--switch', '1')
        self.assertEqual(report.returncode, 0, report.stderr)
        result = json.loads(report.stdout)
        # Step 0 was helpful, but by the time its labels arrive the bank has changed.
        self.assertEqual([s['mode'] for s in result['steps']],
                         ['initial_probe', 'initial_probe', 'waiting', 'waiting', 'retired',
                          'retired', 'withdrawn', 'withdrawn'])
        self.assertEqual(result['totals'], dict(n=64, correct=28, local=28, checks=16,
                                               uses=0, probes=16, repairs=0, harms=0))
        self.check_final(self.root/'changed')

    def test_full_tail_and_content_permutations(self):
        def run(name):
            result = ko.run(self.start, self.root/name, self.sources, self.lessons,
                            lab=True, lag=150, switch=4)
            self.check_final(self.root/name)
            return result
        before = run('first')
        self.assertEqual(before['tail'], 8)
        self.assertEqual(before['totals']['checks'], 16)
        self.assertEqual(before['totals']['uses'], 0)
        self.assertEqual([s['learned'] for s in before['steps']], [0]*8)
        for path in [self.start, *self.lessons]:
            path.write_bytes(b''.join(reversed(path.read_bytes().splitlines(keepends=True))))
        for path in self.sources:
            bank = jv.unpack(io.unseal(path.read_bytes(), jv.SOURCE))
            path.write_bytes(io.seal(jv.SOURCE, jv.payload(bank[::-1], anonymous=False)))
        self.assertEqual(run('permuted'), before)

    def test_corrupt_delayed_input_and_alias_after_switch_cannot_publish(self):
        last = self.lessons[-1]
        clean = last.read_bytes()
        last.write_bytes(clean.replace(b'privateClass3', b'privateOther'))
        with self.assertRaises(ValueError):
            ko.run(self.start, self.root/'bad', self.sources[:1], self.lessons,
                   lab=True, lag=150, withdraw=1)
        self.assertFalse((self.root/'bad').exists())
        last.write_bytes(clean)
        original = jv.unpack(io.unseal(self.sources[0].read_bytes(), jv.SOURCE))
        self.sources[1].write_bytes(io.seal(jv.SOURCE, jv.payload(original[::-1], anonymous=False)))
        with self.assertRaises(ValueError):
            ko.run(self.start, self.root/'alias', self.sources, self.lessons, lab=True, switch=4)
        self.assertFalse((self.root/'alias').exists())
