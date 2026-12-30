"""Restart FT at its local payment boundary, including torn and foreign data."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scripts import resume11hw as hw

hb,journal = hw.hb,hw.journal


class ResumeTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.course = hw.Course(30)
        cls.contract = cls.course.contract()
        cls.intro = cls.course.intro(cls.course.initial())

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/'lessons.db'
        journal.create(self.path,self.contract,self.intro)

    def test_real_process_exit_before_and_after_confirmation(self):
        result = hw.experiment(self.path.with_name('run.db'),30)
        self.assertEqual(result['exits'],[71,72,0])
        self.assertEqual([row['opening'] for row in result['rows'][::2]],[4,8,4])
        self.assertEqual(result['rows'][0]['receipts'][0]['charge'],[1,1,1,-1])
        self.assertEqual(result['rows'][0]['receipts'][0]['actions'],128)

    def test_wrong_series_and_invalid_seed(self):
        c = self.course
        n,root = c.roster[0]
        s = hb.start(c.copies,n,root=root)
        for bad in (True,0,-1,1.0):
            with self.assertRaises(ValueError):
                hb.start(c.copies,n,root=bad)
            with self.assertRaises(ValueError):
                hb.Room(c.copies,n,0,c.head,c.model,root=bad)
        with self.assertRaises(ValueError):
            hb.Room(c.copies,n+1,0,c.head,c.model,root=root).menu(s,'flex',None)

    def test_committed_work_is_not_replayed(self):
        c = self.course
        c.advance(self.path,0)
        room = hb.Room
        with patch.object(hb,'start',side_effect=AssertionError), patch.object(hb,'Room',wraps=room) as rooms:
            c.advance(self.path,1)
        self.assertEqual([args.args[2] for args in rooms.call_args_list],[1]*4)
        self.assertEqual(len(journal.read(self.path,self.contract)[1]),2)

    def test_invalid_requests_never_enter_room(self):
        c = self.course
        with self.assertRaises(FileExistsError):
            journal.create(self.path,self.contract,self.intro)
        with patch.object(c,'teach',side_effect=AssertionError):
            for bad in (1,False,-1,6):
                with self.assertRaises(journal.StalePeriod):
                    c.advance(self.path,bad)
            for key,change in [('arm','own'),('policy','other'),('caps',[8,4,8]),('roster',list(reversed(c.roster)))]:
                changed = hw.encode(dict(json.loads(self.contract),**{key:change}))
                with self.assertRaisesRegex(ValueError,'different FT course'):
                    journal.advance(self.path,changed,0,None)
        self.assertFalse(journal.read(self.path,self.contract)[1])

    def test_mutated_receipts_and_missing_tail(self):
        c = self.course
        row = json.loads(c.advance(self.path,0))
        for field in ('seed','active','lessons','counts','charge','owner','overlay','right','extra'):
            copy = json.loads(hw.encode(row))
            values = copy['receipts'][0]
            if field in ('seed','owner'):
                values[field] = copy['receipts'][1][field]
            elif field=='lessons':
                values[field][0][0] = 'diagnose'
            elif field=='counts':
                values[field][2] = 1  # invisible
            elif field=='right':
                values[field] = sum(values['counts'])+5*values['seen'].count(False)+1
                self.assertLessEqual(values[field],40)
            elif field=='extra':
                values[field] = 'unregistered'
            else:
                values[field][0] = 42
            with self.subTest(field=field), self.assertRaises(ValueError):
                c.restore(self.intro,(hw.encode(copy),))
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('DELETE FROM receipt')
        with self.assertRaisesRegex(ValueError,'unconfirmed FT'):
            c.advance(self.path,0)

    def test_dropped_tip_rolls_back_whole_group(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('CREATE TRIGGER lost BEFORE UPDATE ON head BEGIN SELECT RAISE(IGNORE); END')
        with self.assertRaises(ArithmeticError):
            self.course.advance(self.path,0)
        self.assertFalse(journal.read(self.path,self.contract)[1])

    def test_only_one_writer_can_start_same_period(self):
        def attempt(_):
            try:
                self.course.advance(self.path,0)
            except journal.StalePeriod:
                return False
            return True
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(pool.map(attempt,range(2)),[True,False])
        self.assertEqual(len(journal.read(self.path,self.contract)[1]),1)
