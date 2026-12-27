"""Charge before dispatch, retry by identity and fail closed on stale state."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import choice11ed as ed
from vibeweights.durable11ej import Durable

ROOT = Path(__file__).resolve().parents[1]


def plan():
    data = ed.du.material()
    offers = tuple(f.tokens for f, _, _ in data)
    log, actual = ed.teach_run(data, ed.ActionSchool(offers), offers, 0, 'value', True)
    idx = tuple(log)[6]
    return offers, 'value', log, idx, actual[idx]


class DurableTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.args = plan()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        self.env = dict(os.environ, PYTHONPATH=os.pathsep.join(
            str(ROOT / part) for part in ('src', 'scripts', 'tests')))

    def load(self, create=False, budget=1, session='a'):
        return Durable(self.out/session, budget, *self.args, session=session, create=create)

    def test_hard_exit_before_reply(self):
        self.load(True)
        command = """import os, sys
from test_durable11ej import plan, Durable
job = Durable(sys.argv[1], 1, *plan(), session='a')
job.advance(lambda key, i: os._exit(47))
"""
        result = subprocess.run([sys.executable, '-c', command, self.out/'a'],
                                env=self.env, timeout=60, cwd=self.out)
        self.assertEqual(result.returncode, 47)
        self.assertEqual(self.load().used, 1)
        self.assertIsNotNone(self.load().pending)

    def test_retry_invalid_and_failed_same_key_at_limit(self):
        requests = []

        def error(key, i):
            requests.append((key, i))
            self.assertEqual(self.load().used, 1)
            raise TimeoutError

        with self.assertRaises(TimeoutError):
            self.load(True).advance(error)
        with self.assertRaises(ValueError):
            self.load().advance(lambda k, i: requests.append((k, i)) or True)
        job = self.load()
        self.assertIsNone(job.advance(lambda k, i: requests.append((k, i)) or 0))
        self.assertEqual(len(requests), 3)
        self.assertEqual(len(set(requests)), 1)
        self.assertEqual(self.load().used, 1)
        self.load().advance(self.fail)
        self.assertIn(requests[0][1], self.load().path)

    def test_stale_handle_and_distinct_sessions(self):
        stale = self.load(True)
        keys = []
        for job in (self.load(), self.load(True, session='b')):
            job.advance(lambda k, i: keys.append(k) or 0)
        self.assertEqual(len(set(keys)), 2)
        with self.assertRaises(ValueError):
            stale.advance(self.fail)

    def test_already_answered_reservation_does_not_dispatch(self):
        with self.assertRaises(TimeoutError):
            self.load(True).advance(lambda k, i: (_ for _ in ()).throw(TimeoutError()))
        stale = self.load()
        self.load().advance(lambda k, i: 0)
        with self.assertRaisesRegex(ValueError, 'stale job handle'):
            stale.advance(lambda k, i: self.fail('duplicate dispatch'))

    def test_budget_and_damage(self):
        self.assertIsNone(self.load(True, 0).advance(self.fail))
        with self.assertRaises(ValueError):
            self.load(budget=1)
        with self.assertRaises(FileExistsError):
            self.load(True)
        with closing(sqlite3.connect(self.out/'a')) as db, db:
            db.execute("UPDATE job SET key='altered'")
        with self.assertRaises(ValueError):
            self.load(budget=0)

    def test_cli_separate_processes(self):
        for stage in ('save', 'run', 'replay', 'replay'):
            subprocess.run([sys.executable, ROOT/'scripts/durable11ej.py', '--out', self.out, stage],
                           cwd=self.out, env=self.env, timeout=60, check=True, capture_output=True)
        report = json.loads((self.out/'durable.json').read_text())
        self.assertEqual((report['calls'], report['charged'], report['effects']), (9, 8, 8))
