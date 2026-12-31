"""KO end-to-end laboratory trials with generated JV donors and delayed batches."""
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from scripts import live11ko as ko
from vibeweights import deploy11jv as io
from vibeweights import transfer11jv as jv


ROOT = Path(__file__).resolve().parents[1]
DEMO = runpy.run_path(str(ROOT/'docs/evidence/pt11/lease11kk/demo_ko.py'))
CLI = ROOT/'scripts/live11ko.py'


class Live(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.initial, self.lessons = DEMO['inputs'](self.root)
        self.banks = [self.export(self.root/name) for name in ('A', 'B')]

    def export(self, data):
        packet = self.root/(data.name+'.jv')
        packet.write_bytes(jv.source(jv.train(data)[1]))
        return packet

    def trial(self, name='new', banks=None, lessons=None, **options):
        return ko.run(self.initial, self.root/name, self.banks[:1] if banks is None else banks,
                      self.lessons if lessons is None else lessons, lab=True, **options)

    def test_isolated_cli_export_and_deployment(self):
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        with TemporaryDirectory() as work:
            result = DEMO['demo'](Path(work))
        self.assertEqual(result['totals']['repairs'], 6)
        self.assertEqual({p.name: p.read_bytes() for p in self.root.iterdir()}, before)

    def test_calibration_assignment_compile_and_predictions_really_skipped(self):
        with patch.object(ko.kd, 'decide', wraps=ko.kd.decide) as kd, \
                patch.object(ko.kd.jy.ju, 'calibrate', wraps=ko.kd.jy.ju.calibrate) as cal, \
                patch.object(ko.kd.jy, 'compile_head', wraps=ko.kd.jy.compile_head) as comp, \
                patch.object(ko, 'predict', wraps=ko.predict) as pred:
            result = self.trial(banks=self.banks, switch=4, withdraw=8, lag=2)
        self.assertEqual([x.call_count for x in (cal, kd, comp, pred)], [3, 3, 3, 12])
        self.assertEqual([x.args[0].shape[1] for x in cal.call_args_list], [2, 4, 6])
        self.assertEqual([s['changed_rows'] for s in result['steps']],
                         [4, None, None, 4, 0, None, None, None, None])
        self.assertEqual([s['version'] for s in result['steps']], [1]*4+[2]*4+[0])
        self.assertEqual(result['totals']['checks'], 24)

    def test_each_local_fit_matches_only_earlier_deliveries(self):
        # Use the independent JV training file API to rederive each local head.
        probe = self.root/'prefix'
        with patch.object(ko, '_forecast', wraps=ko._forecast) as observed:
            self.trial(lag=2)
        self.assertEqual(observed.call_count, len(self.lessons))
        for i, call in enumerate(observed.call_args_list):
            prefix = [self.initial, *self.lessons[:max(0, i-2)]]
            probe.write_bytes(b''.join(p.read_bytes() for p in prefix))
            self.assertTrue(np.array_equal(jv.train(probe)[1], call.args[3]))
        final, _ = io.load(self.root/'new')
        probe.write_bytes(b''.join(p.read_bytes() for p in [self.initial, *self.lessons]))
        self.assertTrue(np.array_equal(final, jv.train(probe)[1]))

    def test_unseen_labels_do_not_change_forecasts_or_decisions(self):
        def forecasts(name):
            with patch.object(ko, 'predict', wraps=ko.predict) as pred:
                result = self.trial(name, lag=100)
            return result, [tuple(a.tobytes() for a in c.args) for c in pred.call_args_list]
        x, before = forecasts('before')
        raw = self.lessons[0].read_bytes()
        self.lessons[0].write_bytes(raw.replace(b'"0"', b'"tmp"').replace(b'"1"', b'"0"')
                                    .replace(b'"tmp"', b'"1"'))
        y, after = forecasts('after')
        self.assertEqual((x['steps'], before), (y['steps'], after))
        self.assertEqual([s['mode'] for s in y['steps']], ['initial_probe']+['waiting']*8)
        self.assertEqual(y['tail'], 9)
        self.assertNotEqual((self.root/'before/head.jo').read_bytes(),
                            (self.root/'after/head.jo').read_bytes())

    def test_no_old_positive_approval_after_switch(self):
        result = self.trial(banks=self.banks, switch=1, lag=2)
        self.assertEqual([s['mode'] for s in result['steps'][:5]],
                         ['initial_probe', 'initial_probe', 'waiting', 'waiting', 'retired'])

    def test_row_permutation_and_noncanonical_source(self):
        before = self.trial('before', lag=1)
        for path in [self.initial, *self.lessons]:
            path.write_bytes(b''.join(reversed(path.read_bytes().splitlines(keepends=True))))
        packet = self.banks[0]
        rows = jv.unpack(io.unseal(packet.read_bytes(), jv.SOURCE))
        packet.write_bytes(io.seal(jv.SOURCE, jv.payload(rows[::-1], anonymous=False)))
        after = self.trial('after', lag=1)
        self.assertEqual(before, after)
        for item in ('head.jo', 'labels.json'):
            self.assertEqual((self.root/'before'/item).read_bytes(), (self.root/'after'/item).read_bytes())

    def test_invalid_schedule_or_missing_lab_before_read(self):
        for lab in (False, 1, 'true'):
            with self.assertRaises(ko.InputError):
                ko.run(None, self.root/'new', [], [], lab=lab)
        for opts in [dict(lag=True), dict(lag=-1), dict(switch=2), dict(banks=[]),
                     dict(banks=self.banks*2), dict(banks=self.banks), dict(lessons=[]),
                     dict(banks=self.banks, switch=True), dict(banks=self.banks, switch=0),
                     dict(banks=self.banks, switch=4, withdraw=4), dict(withdraw=False),
                     dict(withdraw=10)]:
            with self.subTest(opts=opts), patch.object(ko, '_read') as read, self.assertRaises(
                    ko.InputError):
                self.trial(**opts)
            read.assert_not_called()
        self.assertFalse((self.root/'new').exists())

    def test_copies_in_initial_lesson_final_or_reordered_revision(self):
        merged = self.root/'both'
        merged.write_bytes(b''.join(p.read_bytes() for p in [self.initial, *self.lessons]))
        for data in (self.initial, self.lessons[-1], merged):
            with self.assertRaisesRegex(ko.InputError, 'Kopie'):
                self.trial(banks=[self.export(data)], lag=2)
        rows = jv.unpack(io.unseal(self.banks[0].read_bytes(), jv.SOURCE))
        self.banks[1].write_bytes(io.seal(jv.SOURCE, jv.payload(rows[::-1], anonymous=False)))
        with self.assertRaisesRegex(ko.InputError, 'Wiederholter'):
            self.trial(banks=self.banks, switch=1)
        self.assertFalse((self.root/'new').exists())

    def test_duplicate_vectors_in_open_lesson_and_late_invalid_labels(self):
        with self.assertRaisesRegex(ko.InputError, 'JO'):
            self.trial(lessons=self.lessons[:1]*2, lag=2)
        last = self.lessons[-1]
        raw = last.read_bytes()
        for bad in (raw.replace(b'"0"', b'"other"'), b'\n'.join(raw.splitlines()[1:])):
            last.write_bytes(bad)
            with self.assertRaises(ko.InputError):
                self.trial(lag=2)
            self.assertFalse((self.root/'new').exists())

    def test_cli_no_overwrite_no_echo(self):
        private = self.root/'private-input'
        private.write_bytes(b'{"label":"private-label","text":"private-text","label":"A"}\n')
        args = ['initial', 'work', '--source', 'A.jv', '--lesson', private.name]
        for extra, code in [([], 2), (['--la'], 2), (['--lab'], 1),
                            (['--lab', '--switch', 'private-data'], 2)]:
            p = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', CLI, *args, *extra],
                               cwd=self.root, timeout=60, capture_output=True)
            self.assertEqual(p.returncode, code)
            self.assertEqual(p.stdout, b'')
            self.assertNotIn(b'private', p.stderr)
            self.assertNotIn(b'Traceback', p.stderr)
            self.assertFalse((self.root/'work').exists())
        (self.root/'work').mkdir()
        marker = self.root/'work/head.jo'
        marker.write_bytes(b'old')
        with self.assertRaises(FileExistsError):
            self.trial('work')
        self.assertEqual(marker.read_bytes(), b'old')
        self.assertEqual(list(marker.parent.iterdir()), [marker])

    def test_broken_packet_and_model_do_not_publish(self):
        self.banks[1].write_bytes(self.banks[1].read_bytes()[:-4])
        with self.assertRaises(ko.InputError):
            self.trial(banks=self.banks, switch=3)
        (self.root/'kd_fit.json').write_bytes(b'{}')
        with patch.object(ko.kd, 'ARCHIVE', self.root), self.assertRaises(ValueError):
            self.trial()
        self.assertFalse((self.root/'new').exists())
