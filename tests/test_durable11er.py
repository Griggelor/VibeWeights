"""Offline recovery, concurrent decisions and independent serving checks."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
import shutil
import sqlite3
import sys
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import durable11er as lab
from vibeweights.durable11er import Course, sign
from vibeweights.inquiry11ek import Inquiry


class Recovery(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.params = dict(session='trial', scope='quiz', budget=6, teachers=lab.KEYS,
                           seed=[('wave surf', 'sea'), ('wave dark', 'sea'),
                                 ('hill soft', 'land'), ('hill stone', 'land')],
                           offers=['wave white', 'hill bright', 'fish blue', 'fish green'],
                           terms=('carpenter', 'doctor'), cues=('circle', 'square'))
        self.c = self.open()
        self.c.create()

    def open(self, **changes):
        return Course(self.root/'trusted', self.root/'working', **(self.params | changes))

    @staticmethod
    def reply(q, y):
        return q, y, sign(lab.KEYS[q.teacher], q, y)

    def test_silently_discarded_reservation(self):
        with self.c._authority() as (db, _, _):
            db.execute("CREATE TRIGGER skip BEFORE UPDATE ON course BEGIN SELECT RAISE(IGNORE); END")
        with self.assertRaises(ValueError):
            self.c.reserve(0, 'anna', 'eo')
        again = self.open().read()
        self.assertEqual((again.revision, again.pending, again.repaired), (0, None, False))

    def test_pending_revoke_regain_and_cost(self):
        q = self.c.reserve(0, 'anna', 'eo')
        old = (self.c.local/'course11er.json').read_bytes()
        self.assertEqual(self.open().read().pending, q)
        self.assertTrue(self.open().submit(*self.reply(q, 'doctor')))
        next_q = self.c.reserve(2, 'ben', 'ek')
        s = self.c.read()
        self.assertEqual(s.council.ask('quiz', 'hill', 'circle', *self.params['terms']).answer,
                         'doctor')
        self.assertEqual(s.council.wiring, (('land','land'),))
        self.c.replace_source(3, 'anna', 2)
        (self.c.local/'course11er.json').write_bytes(old)
        new = self.open().read()
        self.assertTrue(new.repaired)
        self.assertEqual((new.council.heads, new.pending, new.used), ((), None, 1))
        self.assertEqual(dict(new.generations), {'anna': 2, 'ben': 1})
        for request, y in ((q, 'doctor'), (next_q, 'sea')):
            with self.assertRaisesRegex(ValueError, 'stale'):
                self.c.submit(*self.reply(request, y))
        fresh = self.c.reserve(4, 'anna', 'eo')
        self.assertEqual((fresh.item, fresh.hypothesis, fresh.generation), ('land','circle',2))
        self.c.submit(*self.reply(fresh, 'carpenter'))
        self.assertEqual(self.c.read().council.ask('quiz', 'hill', 'circle',
                                                   *self.params['terms']).answer, 'carpenter')
        for bad in (True, 1, 2):
            with self.assertRaises(ValueError):
                self.c.replace_source(6, 'anna', bad)

    def test_redirect_invalid_response_and_stale_handle(self):
        a = self.c.reserve(0, 'anna', 'ek')
        with self.assertRaises(ValueError):
            self.c.reserve(1, 'ben', 'eo')
        b = self.open().redirect(1, 'ben')
        self.assertEqual((a.kind, a.item, a.hypothesis), (b.kind, b.item, b.hypothesis))
        for bad in (self.reply(a, 'sea'), self.reply(b, 'other'),
                    self.reply(replace(b, revision=True), 'sea'),
                    self.reply(replace(b, generation=True), 'sea'),
                    (b, 'sea', sign(lab.KEYS['anna'], b, 'sea'))):
            with self.assertRaises(ValueError):
                self.c.submit(*bad)
        self.assertEqual(self.c.read().used, 0)
        self.c.submit(*self.reply(b, 'sea'))
        with self.assertRaises(ValueError):
            self.c.redirect(2, 'anna')
        self.assertEqual(dict(self.open().read().charges), {'anna': 0, 'ben': 1})

    def test_competing_replies(self):
        for i, labels in enumerate([['doctor']*4, ['doctor','carpenter']]):
            q = self.c.reserve(2*i, 'anna', 'eo')
            ready = Barrier(len(labels), timeout=10)

            def race(y):
                c = self.open()
                ready.wait()
                try:
                    return 'accepted' if c.submit(*self.reply(q, y)) else 'duplicate'
                except ValueError as exc:
                    if 'stale' not in str(exc):
                        raise
                    return 'stale'

            with ThreadPoolExecutor(max_workers=len(labels)) as pool:
                results = list(pool.map(race, labels))
            self.assertCountEqual(results, ['accepted'] + (['stale'] if i else ['duplicate']*3))
            self.assertEqual(self.c.read().used, i+1)
            self.assertEqual(len(self.c.read().council.school.history), i+1)

    def test_lost_ack_and_return_to_identical_heads(self):
        old = self.c.reserve(0, 'anna', 'eo')
        msg = self.reply(old, 'doctor')
        self.assertTrue(self.c.submit(*msg))
        a = self.c.read()
        self.assertFalse(self.open().submit(*msg))
        self.c.replace_source(2, 'anna', 2)
        new = self.c.reserve(3, 'anna', 'eo')
        self.c.submit(*self.reply(new, 'doctor'))
        b = self.c.read()
        self.assertEqual(a.council.heads, b.council.heads)
        self.assertNotEqual(a.tip, b.tip)
        with self.assertRaises(ValueError):
            self.c.submit(*msg)
        self.assertEqual(self.c.read().used, 2)

    def test_changed_basis_invalidates_pending_and_signatures(self):
        q = self.c.reserve(0, 'ben', 'ek')
        self.c.replace_source(1, 'anna', 2)
        new = self.c.reserve(2, 'ben', 'ek')
        self.assertEqual(q.item, new.item)
        with self.assertRaises(ValueError):
            self.c.submit(*self.reply(q, 'sea'))
        with self.assertRaises(ValueError):
            self.c.submit(new, 'sea', sign(lab.KEYS['ben'], q, 'sea'))
        self.assertEqual(self.c.read().pending, new)
        self.assertEqual(self.c.read().used, 0)

    def test_budget_counts_even_after_replacement(self):
        for i in range(6):
            q = self.c.reserve(i*3, 'anna', 'eo')
            self.c.submit(*self.reply(q, 'doctor'))
            self.c.replace_source(i*3+2, 'anna', i+2)
        self.assertEqual(self.c.read().used, 6)
        with self.assertRaisesRegex(ValueError, 'budget'):
            self.c.reserve(18, 'ben', 'ek')

    def test_plan_and_authority_required(self):
        for changes in (dict(session='else'), dict(offers=['wave new']), dict(budget=7),
                        dict(teachers=dict(lab.KEYS, ben=b'z'*32))):
            with self.assertRaises(ValueError):
                self.open(**changes).read()
        self.c.path.unlink()
        with self.assertRaises(sqlite3.OperationalError):
            self.c.read()
        self.assertFalse(self.c.path.exists())

    def test_reject_partial_journal_rollback(self):
        q = self.c.reserve(0, 'anna', 'eo')
        self.c.submit(*self.reply(q, 'doctor'))
        with sqlite3.connect(self.c.path) as db:
            db.execute('UPDATE course SET raw=?', (b'[]',))
        db.close()
        with self.assertRaisesRegex(ValueError, 'damaged'):
            self.c.read()

    def test_local_loss_while_pending(self):
        q = self.c.reserve(0, 'anna', 'ek')
        for raw in (b'{', b'[]', None):
            dest = self.c.local/'course11er.json'
            if raw is None:
                dest.unlink()
            else:
                dest.write_bytes(raw)
            now = self.open().read()
            self.assertTrue(now.repaired)
            self.assertEqual(now.pending, q)

    def test_separate_locations_and_keys(self):
        with self.assertRaises(ValueError):
            Course(self.root/'inside', self.root, **self.params)
        with self.assertRaises(ValueError):
            self.open(teachers=dict(anna=b'a'*32, ben=b'a'*32))

    def test_reject_implicit_character_lists(self):
        for arg in (dict(offers='fish'), dict(seed=['ab', 'cd']), dict(cues='xy'),
                    dict(terms='ab'), dict(seed=b'ab'), dict(offers=b'xy')):
            with self.subTest(arg=arg), self.assertRaises(ValueError):
                self.open(**arg)

    def test_replay_drift_precedes_cache_repair(self):
        q = self.c.reserve(0, 'anna', 'ek')
        path = self.c.local/'course11er.json'
        old = path.read_bytes()
        original = Inquiry.next_question
        with patch.object(Inquiry, 'next_question', lambda s: original(s, 'direct')):
            with self.assertRaisesRegex(ValueError, 'damaged'):
                self.open().read()
        self.assertEqual(path.read_bytes(), old)
        self.c.submit(*self.reply(q, 'sea'))
        path.unlink()
        cost = Inquiry.cost
        with patch.object(Inquiry, 'cost', lambda s, q: tuple(2*n for n in cost(s, q))):
            with self.assertRaises(ValueError):
                self.open().read()
        self.assertFalse(path.exists())

    def test_redirected_directory_does_not_replace_external_files(self):
        external = self.root/'outside'
        external.mkdir()
        sentinel = external/'course11er.json'
        sentinel.write_bytes(b'protected')
        shutil.rmtree(self.c.local)
        self.c.local.symlink_to(external, target_is_directory=True)
        for action in (self.open, self.c.read, lambda: self.c.reserve(0, 'anna', 'ek'),
                       lambda: Course(self.c.path, self.c.local/'sub', **self.params)):
            with self.assertRaises(ValueError):
                action()
        self.assertEqual(sentinel.read_bytes(), b'protected')
        self.assertEqual(list(external.iterdir()), [sentinel])

    def test_ancestor_replaced_after_open(self):
        parent = self.root/'parent'
        parent.mkdir()
        branch = Course(self.c.path, parent/'sub', **self.params)
        parent.rmdir()
        parent.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ValueError):
            branch.read()
        self.assertFalse((self.root/'sub').exists())

    def test_authority_collision(self):
        for name in ('course11er.json', 'course11er.new'):
            path = self.c.local/name
            path.unlink(missing_ok=True)
            with self.assertRaises(ValueError):
                Course(path, self.c.local, **self.params)
            path.hardlink_to(self.c.path)
            with self.assertRaises(ValueError):
                self.c.read()
            self.assertTrue(path.samefile(self.c.path))
            path.unlink()
            path.symlink_to(self.c.path)
            with self.assertRaises(ValueError):
                self.c.read()
            path.unlink()
        self.assertEqual(self.c.read().revision, 0)

    def test_preserve_unrelated_files(self):
        temp = self.c.local/'course11er.new'
        temp.write_bytes(b'other writer')
        self.c.reserve(0, 'anna', 'ek')
        self.assertEqual(temp.read_bytes(), b'other writer')
        cache = self.c.local/'course11er.json'
        shutil.copyfile(self.c.path, cache)
        original = cache.read_bytes()
        with self.assertRaisesRegex(ValueError, 'database'):
            self.c.read()
        self.assertEqual(cache.read_bytes(), original)

    def test_hard_exits(self):
        self.assertEqual(lab.fault_trial(self.root), 12)

    def test_known_panels(self):
        for panel, expected in [('ek', 14), ('next', 8)]:
            with TemporaryDirectory() as tmp:
                result = lab.study(Path(tmp), panel)
            self.assertEqual(result['served']['correct'], expected)
            self.assertEqual(result['additional'], 7)
            self.assertEqual(result['revision'], 35)
