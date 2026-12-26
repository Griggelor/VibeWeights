"""Independent checks through Durable.execute, including a real SQLite write abort."""
from contextlib import closing
from pathlib import Path
import sqlite3
import os
import tempfile
import unittest

from challenge11bm import parameters
from vibeweights.durable11bm import Durable


class DurableGuard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params = parameters()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / 'lernstand.sqlite3'
        self.agent = self.start()

    def start(self, path=None, seed=0):
        return Durable(*self.params, path=path or self.path, seed=seed)

    def sql(self, stmt, args=()):
        with closing(sqlite3.connect(self.path)) as db, db:
            return db.execute(stmt, args).fetchall()

    @staticmethod
    def identity(agent):
        return (agent.revision, agent.updates, agent.policy.export(), agent.rng.getstate(),
                agent.pending, agent.pending_group, agent.frame, agent.style)

    def prepare(self, agent, seconds=13):
        question = agent.execute(f'Fahrt Zeit {seconds} s')
        self.assertEqual(question['selection'], 'adaptive')
        return {'halt': 'Angabe halt 0 s', 'tempo': 'Angabe tempo 0 m/s'}[question['field']]

    def learn(self, agent, seconds=13):
        answer = agent.execute(self.prepare(agent, seconds))
        self.assertEqual((answer['kind'], answer['value']), ('result', 0))

    def test_stale_pending_and_tombstone(self):
        other = self.start()
        pending = self.prepare(other)
        self.learn(self.agent)
        with self.assertRaises(ValueError):
            other.execute(pending)
        stale = self.start()
        self.agent.execute('Widerruf')
        for obsolete in (other, stale):
            for text in ('Widerruf', 'Fahrt zeit 3 s', pending):
                with self.assertRaises(ValueError):
                    obsolete.execute(text)
        self.assertEqual(self.start().updates, 0)
        self.assertEqual(self.sql('SELECT state FROM progress'), [(None,)])

    def test_live_and_reloaded_sessions_refuse_corrupt_state(self):
        self.learn(self.agent)
        pending = self.prepare(self.agent)
        initial = self.identity(self.agent)
        self.sql("UPDATE progress SET state=x'FF'")
        with self.assertRaises(ValueError):
            self.start()
        with self.assertRaises(ValueError):
            self.agent.execute(pending)
        self.assertEqual(self.identity(self.agent), initial)
        self.assertEqual(self.sql('SELECT state FROM progress'), [(b'\xff',)])

    def test_same_revision_replaced_profile(self):
        self.learn(self.agent)
        pending = self.prepare(self.agent)
        path = self.path.with_name('other.sqlite3')
        other = self.start(path)
        self.learn(other, 7)
        self.assertEqual(other.revision, self.agent.revision)
        self.assertNotEqual(other.policy.export(), self.agent.policy.export())
        path.replace(self.path)
        with self.assertRaises(ValueError):
            self.agent.execute(pending)
        self.assertEqual(self.start().policy.export(), other.policy.export())

    def test_local_revoke_removes_payload_from_default_sqlite_file(self):
        self.learn(self.agent)
        # Inspect actual payload fragments on disk, including unallocated pages.
        marker = b'"last":{"zeit":13}'
        self.assertIn(marker, self.path.read_bytes())
        self.agent.execute('Widerruf')
        self.assertFalse(marker in self.path.read_bytes(), 'profile fragment remains after revoke')

    def test_correction_is_atomic_and_forgets_previous_learning(self):
        self.learn(self.agent)
        before = self.identity(self.agent)
        with self.assertRaises(ValueError):
            self.agent.execute('Korrektur zeit 21 s')
        self.assertEqual(self.identity(self.agent), before)
        self.assertEqual(self.start().policy.export(), self.agent.policy.export())
        result = self.agent.execute('Korrektur zeit 5 s')
        self.assertTrue(result['reset'])
        self.assertEqual((result['updates'], result['value']), (0, 0))
        self.assertEqual(self.start().updates, 0)

    def test_failed_sql_write_preserves_open_task_and_last_commit(self):
        self.learn(self.agent)
        pending = self.prepare(self.agent, 2)
        before = self.identity(self.agent)
        self.sql("CREATE TRIGGER stop BEFORE INSERT ON progress BEGIN SELECT RAISE(ABORT,'stop'); END")
        try:
            with self.assertRaises((sqlite3.DatabaseError, ValueError)):
                self.agent.execute(pending)
            self.assertEqual(self.identity(self.agent), before)
            self.assertEqual(self.start().policy.export(), self.agent.policy.export())
        finally:
            self.sql('DROP TRIGGER stop')
        self.assertEqual(self.agent.execute(pending)['updates'], 2)
        self.assertEqual(self.start().updates, 2)

    def test_deduction_not_learning(self):
        for vec, field, response, gold in (
                ('0 1 0', 'achse', 'Angabe achse X', .5),
                ('0.5 0.5 0.5', 'fehler', 'Angabe fehler 10 %', .7)):
            result = self.agent.execute('Messnotiz Plus | ' + vec)
            self.assertEqual((result['selection'], result['field']), ('deduced', field))
            self.assertAlmostEqual(self.agent.execute(response)['value'], gold)
        self.assertEqual((self.agent.updates, self.start().updates), (0, 0))

    def test_three_gaps_and_restart_without_pending_question(self):
        values = {'achse': 'X', 'ausgang': 'Plus', 'fehler': '10 %'}
        for i in range(5):
            result = self.agent.execute('Messnotiz | 0.1 0.2 0.3')
            remaining = values.copy()
            for step, expected in enumerate(('adaptive', 'adaptive', 'single')):
                self.assertEqual(result['selection'], expected)
                field = result['field']
                result = self.agent.execute(f'Angabe {field} {remaining.pop(field)}')
                self.assertEqual(result['updates'], 2*i+min(step+1, 2))
                restored = self.start(seed=81)
                self.assertIsNone(restored.pending)
                self.assertIsNone(restored.frame)
                self.assertEqual(restored.policy.export(), self.agent.policy.export())
                self.assertEqual(restored.rng.getstate(), self.agent.rng.getstate())
            self.assertAlmostEqual(result['value'], .54)
        blob, = self.sql('SELECT state FROM progress')[0]
        self.assertNotIn(b'Messnotiz', blob)
        self.assertNotIn(b'0.1 0.2 0.3', blob)

    def test_removed_database_is_not_recreated_by_live_session(self):
        self.learn(self.agent)
        self.path.unlink()
        with self.assertRaises((sqlite3.Error, OSError, ValueError)):
            self.agent.execute('Widerruf')
        self.assertFalse(self.path.exists())
        self.assertEqual(self.start().updates, 0)

    @unittest.skipUnless(os.name == 'posix', 'POSIX file modes')
    def test_permissions_rechecked_on_every_open(self):
        self.learn(self.agent)
        self.path.chmod(0o644)
        with self.assertRaises(ValueError):
            self.agent.execute('Widerruf')
        with self.assertRaises(ValueError):
            self.start()
        self.path.chmod(0o600)
        self.assertEqual(self.start().updates, 1)
