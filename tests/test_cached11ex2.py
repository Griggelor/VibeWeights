from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import asdict, replace
from pathlib import Path
import json
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Event
import unittest
from unittest.mock import patch

from scripts import registry11ex as ex
from vibeweights.cached11ex2 import Reader
from vibeweights.durable11er import sign
from vibeweights.registry11ex import _RegistryReplay


class CachedTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.writer = ex.registry(self.root)
        self.course = ex.registry(self.root)
        self.s = ex.teach(self.writer)
        self.raw = ex.receipt(self.s, 0)
        self.s = ex.install(self.writer, self.s, self.raw)
        self.reader = Reader(self.course)

    def test_actual_replay_count_and_reset(self):
        events = []
        apply = _RegistryReplay.apply

        def counted(state, event):
            events.append(event[0])
            return apply(state, event)

        with patch.object(_RegistryReplay, 'apply', counted):
            self.assertEqual(self.reader.observe(), (self.s, 'verified'))
            self.assertEqual(events, ['reserve', 'submit']*2 + ['select', 'admit'])
            events.clear()
            self.assertEqual(self.reader.observe(), (self.s, 'hit'))
            self.assertEqual(events, [])
            self.reader.clear()
            self.assertEqual(self.reader.read(), self.s)
            self.assertEqual(len(events), 6)
            self.assertEqual(Reader(self.course).read(), self.s)
            self.assertEqual(len(events), 12)

    def test_limit_has_no_partial_result(self):
        for limit in (True, -1, 1 << 24):
            with self.assertRaises(ValueError):
                Reader(self.course, limit=limit)
        r = Reader(self.course, limit=1)
        for _ in range(2):
            self.assertEqual(r.observe(), (self.s, 'uncached'))
            self.assertIsNone(r._entry)

    def test_revision_zero_rejects_non_list_and_malformed_events(self):
        fresh = self.root/'empty'
        fresh.mkdir()
        course = ex.registry(fresh)
        course.create()
        initial = course.read()
        reader = Reader(course)
        work = course.local/'course11er.json'
        original = work.read_bytes()
        with closing(sqlite3.connect(course.path)) as db:
            for body in (b'{}', b'""', b'null', b'[ ]', b'[[]]', b'[{}]', b'[null]',
                         b'[[42]]', b'[["reserve"]]', b'[["submit"]]', b'["reserve"]', '[]'):
                with self.subTest(body=body):
                    reader.read()
                    with db:
                        db.execute('UPDATE course SET raw=?', (body,))
                    for fn in (reader.read, course.read, lambda: course.reserve(0, 'mentor', 'eo')):
                        with self.assertRaises(ValueError):
                            fn()
                    self.assertEqual(work.read_bytes(), original)
                    with db:
                        db.execute('UPDATE course SET raw=?', (b'[]',))
                    self.assertEqual(reader.read(), initial)

    def test_malformed_delivery_and_signature(self):
        changed = ex.receipt(self.s, 1)
        q = self.writer.select(6, ex.pin(changed))
        self.reader.read()
        work = self.course.local/'course11er.json'
        original = work.read_bytes()
        with closing(sqlite3.connect(self.course.path)) as db:
            events = json.loads(db.execute('SELECT raw FROM course').fetchone()[0])
            invalid = [*events, ['admit', 7, asdict(q), None]]
            signature = [events[0], [*events[1][:-1], None]]
            for rows in (invalid, signature):
                body = json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()
                with db:
                    db.execute('UPDATE course SET raw=?', (body,))
                for read in (self.reader.read, self.course.read):
                    with self.assertRaisesRegex(ValueError, 'damaged journal event'):
                        read()
                self.assertEqual(work.read_bytes(), original)

    def test_exact_plan_types_and_teacher_key(self):
        class Mapping(dict):
            pass
        class Links(tuple):
            pass
        for change in (lambda c: setattr(c, 'parents', Mapping(c.parents)),
                       lambda c: c.parents.update(alpha=Links(c.parents['alpha'])),
                       lambda c: c.keys.update(mentor=b'x'*32)):
            c = ex.registry(self.root)
            reader = Reader(c)
            reader.read()
            change(c)
            for fn in (c.read, reader.read):
                with self.assertRaises(ValueError):
                    fn()

    def test_hidden_heads_cannot_be_substituted_by_equal_data(self):
        self.reader.read()
        council = self.reader._entry.view.branch.active.council
        object.__setattr__(council, 'heads', asdict(council)['heads'])
        self.assertEqual(self.reader.observe(), (self.s, 'verified'))
        self.assertEqual(self.reader.read().branch.ask('discovery', 'ton', 'calm').answer, 'manager')

    def test_journal_requires_exact_bytes_and_tip(self):
        self.reader.read()
        with closing(sqlite3.connect(self.course.path)) as db:
            raw, tip = db.execute('SELECT raw,tip FROM course').fetchone()
            for body, digest in ((raw+b' ', tip), (raw.replace(b'alpha', b'omega'), tip),
                                 (raw, 'a'*64)):
                self.assertNotEqual((body, digest), (raw, tip))
                with db:
                    db.execute('UPDATE course SET raw=?, tip=?', (body, digest))
                with self.assertRaises(ValueError):
                    self.reader.read()
                with db:
                    db.execute('UPDATE course SET raw=?, tip=?', (raw, tip))
                self.assertEqual(self.reader.observe(), (self.s, 'verified'))
            with db:
                db.execute('DELETE FROM course')
            with self.assertRaisesRegex(ValueError, 'missing authority'):
                self.reader.read()

    def test_changed_plan_even_if_same_json(self):
        self.reader.read()
        self.course.parents['alpha'] = ['relay']
        self.assertEqual(self.course.root, self.course._plan())
        with self.assertRaises(ValueError):
            self.reader.read()
        self.course.parents['alpha'] = ('relay',)
        self.reader.read()
        self.course.budget += 1
        with self.assertRaisesRegex(ValueError, 'changed plan'):
            self.reader.read()

    def test_corrupted_cache_and_returned_heads(self):
        for path in ('verified', 'hit'):
            view, seen = self.reader.observe()
            self.assertEqual(seen, path)
            object.__setattr__(view.branch.active.council, 'heads', ())
        self.assertEqual(self.reader.observe(), (self.s, 'hit'))
        entry = self.reader._entry
        object.__setattr__(entry.view.branch.active.council, 'heads', ())
        self.assertEqual(self.reader.observe(), (self.s, 'verified'))
        self.reader._entry = replace(self.reader._entry, work=b'garbage')
        self.assertEqual(self.reader.observe(), (self.s, 'verified'))
        self.assertEqual(self.reader.read().branch.ask('discovery', 'ton', 'calm').answer, 'manager')

    def test_working_copy_checked_on_hit(self):
        path = self.course.local/'course11er.json'
        self.reader.read()
        original = path.read_bytes()
        path.write_bytes(b'{}')
        self.assertEqual(self.reader.observe(), (replace(self.s, repaired=True), 'hit'))
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(self.reader.observe(), (self.s, 'hit'))
        path.write_bytes(b'SQLite format 3\x00')
        with self.assertRaisesRegex(ValueError, 'database at cache path'):
            self.reader.read()

    def test_visible_selection_correction_and_withdrawal(self):
        self.reader.read()
        changed = ex.receipt(self.s, 0, phrase='wartezeit vorbei')
        q = self.writer.select(6, ex.pin(changed), replaces=ex.pin(self.raw))
        self.assertEqual(self.reader.observe(), (self.writer.read(), 'verified'))
        self.assertEqual(self.reader.read().selection, q)
        s = self.writer.admit(q, changed)
        self.assertEqual(self.reader.observe(), (s, 'verified'))
        view, path = self.reader.observe()
        self.assertEqual(path, 'hit')
        self.assertEqual(view.branch.ask('discovery', 'ofen probe vertagt', 'calm').answer,
                         'assistant')
        self.assertEqual(view.branch.ask('discovery', 'ofen wartezeit vorbei', 'calm').reason,
                         'withheld')
        stale = (self.course.local/'course11er.json').read_bytes()
        empty = self.writer.withdraw(s.revision, ex.pin(changed))
        (self.course.local/'course11er.json').write_bytes(stale)
        self.assertEqual(self.reader.observe(), (replace(empty, repaired=True), 'verified'))
        self.assertEqual(self.reader.observe(), (empty, 'hit'))
        self.assertIsNone(self.reader.read().branch.ask('discovery', 'ton', 'calm').answer)

    def test_signed_lesson_and_parent_change(self):
        self.reader.read()
        q = self.writer.reserve(6, 'mentor', 'ek')
        self.assertEqual(self.reader.read().pending, q)
        self.writer.submit(q, 'bakery', sign(ex.KEYS['mentor'], q, 'bakery'))
        self.assertEqual(self.reader.observe(), (self.writer.read(), 'verified'))
        self.assertEqual(self.reader.read().used, 3)
        s = self.writer.replace_source(8, 'mentor', 2)
        self.assertEqual(self.reader.observe(), (s, 'verified'))
        self.assertEqual((self.reader.read().members, s.parent_revision), ((), 9))

    def test_read_serializes_with_external_writer(self):
        self.reader.read()
        started, entered = Event(), Event()
        sync = self.course._sync_work

        def slow(work):
            started.set()
            if not entered.wait(5):
                raise TimeoutError('writer did not start')
            return sync(work)

        def switch():
            if not started.wait(5):
                raise TimeoutError('reader did not start')
            entered.set()
            return self.writer.replace_source(6, 'origin', 2)

        with patch.object(self.course, '_sync_work', slow), ThreadPoolExecutor(2) as pool:
            later = pool.submit(switch)
            self.assertEqual(self.reader.observe(), (self.s, 'hit'))
            new = later.result(timeout=10)
        self.assertEqual(new.members, ())
        self.assertEqual(self.reader.observe(), (new, 'verified'))
        self.assertEqual(self.reader.observe(), (new, 'hit'))

    def test_inherited_lock_is_never_entered(self):
        with patch.object(self.reader, '_lock', None), patch('vibeweights.cached11ex2.os.getpid', return_value=-1):
            with self.assertRaisesRegex(RuntimeError, 'new EX reader'):
                self.reader.read()

    def test_isolated_restart(self):
        self.reader.read()
        root = Path(__file__).resolve().parents[1]
        code = """
import sys
from pathlib import Path
sys.path[:0] = sys.argv[1:3]
import registry11ex as ex
from vibeweights.cached11ex2 import Reader
r = Reader(ex.registry(Path.cwd()))
for _ in range(2):
    view, path = r.observe()
    print(path, view.tip, view.branch.ask('discovery', 'ton', 'calm').answer)
"""
        result = subprocess.check_output([sys.executable, '-I', '-B', '-c', code,
                                          str(root/'src'), str(root/'scripts')],
                                         cwd=self.root, timeout=15, text=True)
        self.assertEqual(result.splitlines(), [f'{path} {self.s.tip} manager'
                                               for path in ('verified', 'hit')])
