"""KU CLI, isolated withdrawal and one selected intervention at a time."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from scripts import select11ku as ku, holdout11ks as ks
from vibeweights import deploy11jv as io
from vibeweights import transfer11jv as jv


ROOT = Path(__file__).resolve().parents[1]
DEMO = runpy.run_path(str(ROOT/'docs/evidence/pt11/lease11kk/demo_ku.py'))
CLI = ROOT/'scripts/select11ku.py'


class Select(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        DEMO['inputs'](self.root)
        self.data = self.root/'local'
        self.packet = self.root/'remote.jv'
        self.packet.write_bytes(jv.source(jv.train(self.root/'remote')[1]))

    def run_cli(self, tool, *args, status=0):
        proc = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', tool, *args],
                              cwd=self.root, capture_output=True, timeout=90)
        self.assertEqual(proc.returncode, status, proc.stderr)
        self.assertNotIn(b'Traceback', proc.stderr)
        self.assertNotIn(b'private-', proc.stderr+proc.stdout)
        if status:
            self.assertFalse(proc.stdout)
        return proc.stdout, proc.stderr

    def select(self, name='new', price=1):
        return ku.build(self.data, self.root/name, source=self.packet, price=price, lab=True)

    def test_isolated_price_change_and_exact_withdrawal(self):
        with TemporaryDirectory() as tmp:
            report = DEMO['demo'](Path(tmp))
        self.assertEqual(report['correct'], {'1': 8, '4': 0, 'withdrawn': 0})
        self.assertTrue(report['identical_after_withdrawal'])

    def test_only_selected_method_compiled(self):
        kr = ks.kr
        with patch.object(kr, 'compile_one', wraps=kr.compile_one) as compile_head, \
                patch.object(kr.kl.kd, 'load', side_effect=AssertionError('unexpected KD load')):
            a = self.select('low', 1)
            b = self.select('high', 4)
        self.assertEqual([x.args[0] for x in compile_head.call_args_list], ['full', 'own'])
        self.assertEqual((a['changed_rows'], b['changed_rows']), (8, 0))
        original = jv.train(self.data)[1]
        guest = jv.train(self.root/'remote')[1]
        # All eight descriptors have an unambiguous counterpart, in reverse order.
        expected = 2*original + guest[::-1]
        expected = np.rint(32768*expected/np.linalg.norm(expected, axis=1, keepdims=True))
        self.assertTrue(np.array_equal(io.load(self.root/'low')[0], expected))
        self.assertTrue(np.array_equal(io.load(self.root/'high')[0], original))

    def test_local_reconstruction_in_minimal_tree_without_study_code(self):
        # A non-KS local corpus with unequal class sizes is valid JV training.
        self.data.write_bytes(b'{"label":"A","text":"sky"}\n{"label":"B","text":"sea"}\n'
                              b'{"label":"A","text":"cloud"}\n')
        tool = self.root/'scripts/select11ku.py'
        tool.parent.mkdir()
        shutil.copyfile(CLI, tool)
        lib = self.root/'src/vibeweights'
        lib.mkdir(parents=True)
        for name in ('__init__', 'deploy11jv', 'transfer11jv', 'portable11jo',
                     'assignment11js', 'intent11jo'):
            shutil.copyfile(ROOT/'src/vibeweights'/(name+'.py'), lib/(name+'.py'))
        names, head = jv.train(self.data)
        self.packet.unlink()
        out, _ = self.run_cli(tool, self.data, 'deployed', '--lab', '--price', '1')
        self.assertFalse(json.loads(out)['source'])
        self.assertEqual((self.root/'deployed/head.jo').read_bytes(), io.JO['pack'](head))
        self.assertEqual((self.root/'deployed/labels.json').read_bytes(),
                         io.manifest(io.JO['pack'](head), names))

    def test_row_order_and_renamed_anonymous_packet(self):
        result = self.select('initial')
        self.data.write_bytes(b''.join(reversed(self.data.read_bytes().splitlines(keepends=True))))
        rows = jv.unpack(io.unseal(self.packet.read_bytes(), jv.SOURCE))
        self.packet = self.root/'other'
        self.packet.write_bytes(io.seal(jv.SOURCE, jv.payload(rows[::-1], anonymous=False)))
        self.assertEqual(result, self.select('repeated'))
        for f in ('head.jo', 'labels.json'):
            self.assertEqual((self.root/'initial'/f).read_bytes(), (self.root/'repeated'/f).read_bytes())

    def test_unavailable_or_corrupt_history_and_required_kd(self):
        history = self.root/'kr.json'
        with patch.object(ku, 'HISTORY', history):
            with self.assertRaises(FileNotFoundError):
                self.select()
            history.write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError, 'KR'):
                self.select()
        # Force the branch only to test response to damaged KD coefficients.
        (self.root/'kd_fit.json').write_bytes(b'{}')
        with patch.object(ks.kr.Strategy, 'choose', return_value=[ks.kr.METHODS.index('kd')]), \
                patch.object(ks.kl.kd, 'ARCHIVE', self.root), self.assertRaisesRegex(ValueError, 'KD'):
            self.select()
        self.assertFalse((self.root/'new').exists())

    def test_duplicate_self_copy_and_malformed_source(self):
        self.packet.write_bytes(jv.source(jv.train(self.data)[1]))
        with self.assertRaisesRegex(ku.InputError, 'Kopie'):
            self.select()
        self.packet.write_bytes(self.packet.read_bytes()[:-3])
        with self.assertRaises(ValueError):
            self.select()
        self.packet.write_bytes(jv.source(jv.train(self.root/'remote')[1]))
        raw = self.data.read_bytes()
        for bad in (raw.replace(b'blue 1', b'0 Blue!'), raw.replace(b'"0"', b'"1"'),
                    b'\n'.join(raw.splitlines()[1:]), raw[:10]):
            self.data.write_bytes(bad)
            with self.assertRaises(ValueError):
                self.select()
        self.assertFalse((self.root/'new').exists())

    def test_help_and_fail_closed_options(self):
        out, _ = self.run_cli(CLI, '--help')
        for arg in (b'--price', b'--lab', b'--source'):
            self.assertIn(arg, out)
        for argv in [[], ['--lab'], ['--price', '1'], ['--la', '--price', '1'],
                     ['--lab', '--price=1', '--price=4'], ['--lab', '--price', 'private-price'],
                     ['--lab', '--price', '1', '--source', 'A', '--source=B'],
                     ['--lab', '--lab', '--price=4'], ['--lab', '--price=1.0']]:
            errors = StringIO()
            with redirect_stderr(errors), redirect_stdout(StringIO()), self.assertRaises(
                    SystemExit) as caught:
                ku.main(['private-name', str(self.root/'new'), *argv])
            self.assertEqual(caught.exception.code, 2)
            self.assertNotIn('private-', errors.getvalue())
        self.run_cli(CLI, 'private-name', 'new', '--lab', '--price', '1', status=1)
        self.assertFalse((self.root/'new').exists())

    def test_invalid_price_lab_and_no_overwrite(self):
        for price in (-1, 0, 2, True, 1.0, '4', None):
            with self.assertRaises(ku.InputError):
                self.select(price=price)
        with self.assertRaises(ku.InputError):
            ku.build(self.data, self.root/'new', price=1, lab=1)
        self.select()
        before = (self.root/'new/head.jo').read_bytes()
        with self.assertRaises(FileExistsError):
            self.select(price=4)
        self.assertEqual(before, (self.root/'new/head.jo').read_bytes())

    def test_extrapolation_is_reported(self):
        extra = self.root/'large'
        extra.mkdir()
        DEMO['inputs'](extra, count=26)
        out, message = self.run_cli(CLI, extra/'local', 'new', '--lab',
                                    '--price=4', '--source', self.packet)
        self.assertTrue(json.loads(out)['extrapolation'])
        self.assertIn(b'24', message)
