"""Independent dialogue, storage and race checks for local question selection."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
import threading
import unittest

from challenge11bm import parameters
from vibeweights.durable11bm import Durable
from vibeweights.scoped11bn import Scoped


class ScopedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params = parameters()

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'questions.sqlite3'
        self.agent = self.start()

    def start(self, cls=Scoped, path=None):
        return cls(*self.params, path=path or self.path, seed=3)

    def sql(self, stmt):
        with closing(sqlite3.connect(self.path)) as db, db:
            return db.execute(stmt).fetchall()

    @staticmethod
    def state(a):
        return (a.policy.export(), a.updates, a.revision, a.profile.receipt, a.rng.getstate(),
                a.frame, a.style, a.pending, a.pending_group, a.route)

    def prepare(self, prompt, agent=None):
        result = (agent or self.agent).execute(prompt)
        self.assertEqual(result['selection'], 'adaptive')
        k = result['field']
        value = {'tempo': '0 m/s', 'halt': '0 s', 'zeit': '0 s',
                 'porto': '0 €', 'freigrenze': '0 €', 'warenwert': '100 €',
                 'achse': 'X', 'ausgang': 'Plus', 'fehler': '10 %'}[k]
        return f'Angabe {k} {value}'

    def learn(self, prompt, agent=None):
        a = agent or self.agent
        n = a.updates
        self.assertEqual(a.execute(self.prepare(prompt, a))['updates'], n+1)

    def test_scoped_removal_all_groups_disk_and_open_sibling(self):
        old = self.start(Durable)
        for task in ('Fahrt zeit 13 s', 'Fahrt zeit 7 s', 'Fahrt halt 11 s',
                     'Versand warenwert 32 €', 'Versand warenwert 55 €',
                     'Messnotiz | 0.1 0.2 0.3'):
            self.learn(task, old)
        a = self.start()
        previous = json.loads(self.sql('SELECT state FROM progress')[0][0])
        pending = self.prepare('Antworte in JSON: Versand warenwert 9 €', a)
        dialog = self.state(a)[4:]
        marker = b'"last":{"zeit":7}'
        self.assertIn(marker, self.path.read_bytes())
        reply = a.execute('Widerruf Fahrt')
        self.assertEqual(reply, dict(kind='info', reply='Lernwerte für Fahrt gelöscht.',
                                     cleared_scope='fahrt', cleared=False, selection=None,
                                     updates=3, regions=1))
        self.assertEqual(dialog, self.state(a)[4:])
        self.assertNotIn(marker, self.path.read_bytes())
        self.assertNotIn(b'"halt"', self.path.read_bytes())
        self.assertNotIn(b'"tempo"', self.path.read_bytes())
        previous['revision'] += 1
        previous['policy']['banks'] = [row for row in previous['policy']['banks']
                                        if row[0] in (['achse','ausgang','fehler'],
                                                      ['freigrenze','porto'])]
        self.assertEqual(json.loads(self.sql('SELECT state FROM progress')[0][0]), previous)
        self.assertEqual(self.start(Durable).policy.export(), previous['policy'])
        self.assertEqual(a.execute(pending)['updates'], 4)
        self.assertEqual(self.start().updates, 4)
        self.assertNotIn(marker, self.path.read_bytes())

    def test_target_dialog_is_forgotten_and_retraining_starts_fresh(self):
        self.learn('Versand freigrenze 73 €')
        self.learn('Messnotiz | 0.1 0.2 0.3')
        self.learn('Messnotiz 17 % | 0.1 0.2 0.3')
        pending = self.prepare('Messnotiz | 0.1 0.2 0.3')
        a = self.agent
        self.assertEqual(a.execute('WIDERRUF MESSNOTIZ')['updates'], 1)
        self.assertEqual(self.state(a)[5:], (None, 'plain', None, (), None))
        for text in (pending, 'Korrektur fehler 1 %'):
            with self.assertRaises(ValueError):
                a.execute(text)
        self.assertEqual(set(self.start().policy.banks), {('porto', 'warenwert')})
        self.assertNotIn(b'"fehler"', self.path.read_bytes())
        self.learn('Messnotiz 8 % | 0.1 0.2 0.3')
        bank = self.start().policy.banks['achse','ausgang']
        self.assertEqual((bank.n, bank.last), (1, {'fehler': 8}))

    def test_no_implicit_scope_or_global_reset(self):
        self.learn('Fahrt zeit 13 s')
        self.prepare('Versand warenwert 32 €')
        before = self.state(self.agent)
        raw = self.path.read_bytes()
        for bad in ('Widerruf alles', 'Widerruf Fahrt Versand', 'Widerruf Fahrt?',
                    'Widerruf Fahrt nicht', 'Widerruf\tVersand', 'Frage: Widerruf Fahrt',
                    'Widerruf Messnotiz. Antworte kurz', 'Widerruf Verſand'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.agent.execute(bad)
            self.assertEqual(self.state(self.agent), before)
            self.assertEqual(self.path.read_bytes(), raw)

    def test_pending_on_empty_profile_and_stale_writer(self):
        stale = self.start(Durable)
        pending = self.prepare('Fahrt zeit 2 s', stale)
        for revision in (1, 2):
            self.agent.execute('Widerruf Fahrt')
            self.assertEqual(self.sql('SELECT rev,state,check_value FROM progress'),
                             [(revision, None, None)])
            with self.assertRaises(ValueError):
                stale.execute(pending)
        self.learn('Versand warenwert 7 €')
        other = self.start()
        self.learn('Fahrt zeit 2 s')
        with self.assertRaises(ValueError):
            other.execute('Widerruf Versand')
        self.assertEqual(self.start().updates, 2)

    def test_two_writers_exactly_one_commit(self):
        self.learn('Fahrt zeit 13 s')
        self.learn('Versand warenwert 32 €')
        barrier = threading.Barrier(2, timeout=5)

        def revoke(scope):
            a = self.start()
            barrier.wait()
            try:
                return a.execute('Widerruf ' + scope)['cleared_scope']
            except ValueError as e:
                self.assertIn('anderer Sitzung', str(e))
                return None

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(revoke, ('Fahrt', 'Versand')))
        self.assertEqual(outcomes.count(None), 1)
        winner = next(filter(None, outcomes))
        remaining = ('halt','tempo') if winner == 'versand' else ('freigrenze','porto')
        restored = self.start()
        self.assertEqual((restored.revision, restored.updates, set(restored.policy.banks)),
                         (3, 1, {remaining}))

    def test_same_revision_replaced_and_corrupt_profiles(self):
        self.learn('Fahrt zeit 7 s')
        path = self.path.with_name('replacement.sqlite3')
        self.learn('Fahrt zeit 9 s', self.start(path=path))
        path.replace(self.path)
        before = self.state(self.agent)
        for stmt in ('SELECT rev FROM progress', "UPDATE progress SET state=x'FF'"):
            self.sql(stmt)
            raw = self.path.read_bytes()
            with self.assertRaises(ValueError):
                self.agent.execute('Widerruf Fahrt')
            self.assertEqual(self.path.read_bytes(), raw)
            self.assertEqual(self.state(self.agent), before)

    def test_aborted_delete_preserves_memory_dialog_and_db(self):
        self.learn('Fahrt zeit 13 s')
        self.learn('Versand warenwert 32 €')
        pending = self.prepare('Fahrt zeit 2 s')
        before = self.state(self.agent)
        self.sql("CREATE TRIGGER stop AFTER INSERT ON progress BEGIN SELECT RAISE(ABORT,'stop'); END")
        with self.assertRaises(sqlite3.DatabaseError):
            self.agent.execute('Widerruf Fahrt')
        self.assertEqual(self.state(self.agent), before)
        self.assertEqual(self.state(self.start())[:4], before[:4])
        self.sql('DROP TRIGGER stop')
        self.assertEqual(self.agent.execute(pending)['updates'], 3)
        self.assertEqual(self.agent.execute('Widerruf Fahrt')['updates'], 1)

    def test_global_revoke_and_correction_still_reset_everything(self):
        for command in ('Widerruf', 'Korrektur zeit 3 s'):
            self.learn('Versand warenwert 32 €')
            self.learn('Fahrt zeit 13 s')
            result = self.agent.execute(command)
            self.assertTrue(result['cleared'])
            self.assertNotIn('cleared_scope', result)
            self.assertEqual(self.start().updates, 0)
            self.assertEqual(self.sql('SELECT state FROM progress'), [(None,)])
