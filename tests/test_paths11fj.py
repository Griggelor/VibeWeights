from contextlib import redirect_stderr
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from scripts import paths11fj as fj
from vibeweights.paths11fj import alternatives, eligible, predicted

fd = fj.fd


class Paths(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.out, self.front = self.work/'out', self.work/'detached'

    def stage(self, stage, *args):
        return subprocess.check_output(
            [sys.executable, '-B', '-W', 'error', fj.__file__, stage,
             '--out', str(self.out), '--front', str(self.front), *args], timeout=180)

    def test_forecast_math_and_gate(self):
        self.assertEqual(predicted({'x': {'a','b'}, 'y': {'b'}},
                                   {'a': .5, 'b': .75}, ['a','b']), 1.625)
        with self.assertRaisesRegex(ValueError, 'repeated'):
            predicted({}, {}, ['b','b'])
        with self.assertRaises(ValueError):
            alternatives({'a': True})
        arms = alternatives({'a': 90, 'b': 42, 'c': 35})
        self.assertEqual(arms['reverse'], {'a':10,'b':58,'c':65})
        self.assertEqual([len(v) for k,v in arms.items() if k.startswith('split')], [2]*16)
        win = dict(safe_gains=1, concordant=2, discordant=1)
        loss = dict(safe_gains=0, concordant=0, discordant=1)
        self.assertFalse(eligible([win,win,loss,loss]))
        self.assertFalse(eligible([dict(win, safe_gains=0)]*3 + [win]))
        self.assertFalse(eligible([dict(win, concordant=10), loss, loss, dict(loss, safe_gains=1)]))
        self.assertTrue(eligible([win,win,win,loss]))

    def test_reference_and_forecast_isolation(self):
        fd.prepare(self.out, 'probe', self.front)
        with self.assertRaisesRegex(ValueError, 'isolation'):
            fj.freeze(self.out, self.front)
        public = fd.read(self.out, 'public')
        teacher = fd.read(self.out, 'teacher')
        for k in ('exam','teacher'):
            (self.out/(k+'.json')).rename(self.work/k)
        fj.freeze(self.out, self.front)
        plan = fd.read(self.out,'plan')
        for name, bonus in [('none',{}), ('once',plan['local'])]:
            raw, row = fj.continuation(public, name, bonus, 'bits', lambda q:fd.reply(teacher,q))
            ref, audit = fd.teach(public, teacher, bonus, 'bits', 0)
            self.assertEqual(raw, ref)
            self.assertEqual([row[k] for k in ('sent','received','calls')], [110,31,11])
            self.assertEqual(row['model'], audit['model'])
        forecast = fd.read(self.out,'forecast')
        forecast['budgets']['bits']['local']['estimate'] += 1
        for ext in ('.json','.sha256'):
            (self.out/('forecast'+ext)).unlink()
        fd.write(self.out,'forecast',forecast)
        with self.assertRaisesRegex(ValueError,'changed forecast'):
            fj.train(self.out, self.front)

    def test_prices_and_completeness(self):
        row = dict(sent=9,received=3,calls=5,bits=12,path=['a'])
        rows = {k:dict(row) for k in fj.LOCAL}
        fj.tuition(rows, rows, 'bits')
        rows['once'].update(sent=10, received=2)
        with self.assertRaisesRegex(ArithmeticError,'unequal'):
            fj.tuition(rows, rows, 'bits')
        del rows['once']
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            fj.tuition(rows, rows, 'bits')

    def test_local_and_synthetic_read_through_restart(self):
        path = self.work/'local.json'
        raw = self.stage('local')
        local = fj.verify(raw)
        self.assertTrue(local['native_eligible'])
        with self.assertRaisesRegex(ValueError, 'unrecognized'):
            fj.verify(raw+b' ')
        path.write_bytes(raw)
        self.stage('split')
        for p in fd.PANELS:
            for k in ('exam','teacher'):
                (self.out/p/(k+'.json')).rename(self.work/(p+k))
        self.stage('plan','--evidence',str(path))
        calls = []

        def reader(front, keys):
            calls.append(keys)
            n = len(keys)
            matrix = np.random.default_rng(n).normal(size=(n, 2048))
            return matrix, dict(words=sha256('\n'.join(keys).encode()).hexdigest(), calls=n,
                inputs=sha256(matrix.astype('<f8').tobytes()).hexdigest(), revision=fd.ey.R2,
                prefix='The', pooling='suffix-mean', pieces=[1]*n, tokens=2*n,
                rows=n, bytes_read=n*2176, hashed_bytes=2584136912,
                tokenizer_bytes=4827458, verified_bytes=2588964370)

        permit = self.out/'eligible'
        saved = permit.read_bytes()
        permit.write_bytes(b'wrong')
        with self.assertRaisesRegex(ValueError, 'permit'):
            fj.extract(self.out, self.front, 'part', reader)
        permit.write_bytes(saved)
        exam = self.out/'fresh'/'exam.json'
        exam.touch()
        with self.assertRaisesRegex(ValueError,'isolation'):
            fj.extract(self.out, self.front, 'part', reader)
        exam.unlink()
        self.assertEqual(calls, [])
        with redirect_stderr(StringIO()):
            for mode in ('part','full'):
                fj.extract(self.out, self.front, mode, reader)
        self.assertEqual(len(calls), 8)
        for part, full in zip(calls[:4], calls[4:], strict=True):
            self.assertLess(set(part),set(full))
        for p in fd.PANELS:
            (self.work/(p+'teacher')).rename(self.out/p/'teacher.json')
        self.stage('train','--native')
        for p in fd.PANELS:
            for k in ('public','teacher','forecast','plan','part','full'):
                (self.out/p/(k+'.json')).unlink()
            (self.work/(p+'exam')).rename(self.out/p/'exam.json')
        result = self.stage('run')
        self.assertEqual(result,self.stage('run'))
        data = json.loads(result)
        self.assertTrue(data['native_read'])
        self.assertEqual(data['local_sha256'],sha256(raw).hexdigest())
        for p, expected in zip(fd.PANELS,[16,11,6,13],strict=True):
            bits = data['panels'][p]['budgets']['bits']
            self.assertEqual(len(bits['arms']),26)
            self.assertEqual(bits['arms']['none']['right'],expected)
            self.assertEqual(bits['price'],bits['forecast_price'])
            for k, v in local['panels'][p]['budgets']['bits']['arms'].items():
                self.assertEqual(v,bits['arms'][k])
