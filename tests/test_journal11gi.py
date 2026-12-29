"""Exercise the actual GI SQLite boundary and process interruption."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from scripts import journal11gi as lab
from vibeweights.journal11gi import Entry, Journal


class MultiCase(TestCase):
    @classmethod
    def setUpClass(cls):
        parent, state, _ = lab.fg.fa.history('stable', 1100)
        cls.bases = tuple(lab.fg.open_case(parent, case)
                          for case in lab.fg.notices(1100, 'routine', parent, state))

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.log = Journal(Path(folder.name)/'db', self.bases, lab.policies())
        self.before = self.log.create()

    def test_unrelated_transition_preserves_pending_case_only(self):
        a = Entry('report', 0, self.before.token(0), 11, 'first', 'left', True)
        b = Entry('report', 1, self.before.token(1), 11, 'first', 'right', True)
        after = self.log.append(self.before.tip, a)
        with self.assertRaises(ValueError):
            self.log.append(self.before.tip, b)
        self.assertEqual(after.token(1), self.before.token(1))
        self.assertNotEqual(after.token(0), self.before.token(0))
        self.log.append(after.tip, b)
        with self.assertRaises(ValueError):
            Journal(self.log.path, self.bases[::-1], lab.policies()).read()

    def test_refused_sql_write_rollback_and_missing_event(self):
        event = Entry('report', 0, self.before.token(0), 11, 'first', 'ok', True)
        with closing(self.log.connect()) as db, db:
            db.execute('CREATE TRIGGER skip BEFORE UPDATE ON head BEGIN SELECT RAISE(IGNORE); END')
        with self.assertRaises(ValueError):
            self.log.append(self.before.tip, event)
        self.assertEqual(self.log.read(), self.before)
        with closing(self.log.connect()) as db, db:
            db.execute('DROP TRIGGER skip')
        self.log.append(self.before.tip, event)
        with closing(self.log.connect()) as db, db:
            db.execute('DELETE FROM events')
        with self.assertRaises(ValueError):
            self.log.read()

    def test_hard_exit_and_stale_responses(self):
        trial, = lab.run([1100])['series']
        self.assertEqual(trial['sessions'], [6, 6, 7, 9])
        self.assertEqual(len(trial['rejected']), 7)
        self.assertEqual([r[-1][0][0] for r in trial['samples'][7:9]], [None, None])
        self.assertEqual([r[0] for r in trial['samples'][-1][-1]], trial['original'])
