"""Authenticated local bookings, serialisation, crashes and ED3 equivalence."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
import tempfile
from threading import Barrier
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import durable11en as en
from vibeweights.durable11en import RevisionJob, sign


class RevisionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.offers, cls.bad = en.plan(0)
        cls.idx = tuple(cls.bad)[6]
        cls.label = en.ed.swap(cls.bad[cls.idx])

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'job'
        self.job = self.load(create=True)
        self.req = self.job.request(self.idx)
        self.first = en.reply(self.req, self.label)

    def load(self, budget=9, session='test', teachers=en.KEYS, **kwargs):
        return RevisionJob(self.path, budget, self.offers, 'value', self.bad,
                           session=session, teachers=teachers, **kwargs)

    def test_exact_budget_replay_and_stale_clients(self):
        self.assertTrue(self.job.submit(*self.first))
        self.assertFalse(self.job.submit(*self.first))
        for read in (self.job.request, self.job.result):
            with self.assertRaisesRegex(ValueError, 'stale'):
                read()
        job = self.load()
        with self.assertRaises(ValueError):
            job.request(self.idx)
        while job.result() is None:
            req = job.request()
            y = en.ed.ORDERS.index(tuple(en.ed.np.argsort(en.ed.target(*self.data[req[-1]]))))
            last = en.reply(req, y)
            self.assertTrue(job.submit(*last))
            job = self.load()
        self.assertEqual(job.used, 9)
        self.assertFalse(job.submit(*last))
        with self.assertRaisesRegex(ValueError, 'budget'):
            job.request(self.idx)
        with self.assertRaises(ValueError):
            job.submit(*self.first)
        self.assertEqual(self.load().used, 9)

    def test_identity_state_and_payload_binding(self):
        req, y, mac = self.first
        other = (req[0], 'ben', *req[2:])
        for message in [(req, y, sign(en.KEYS['ben'], req, y)),
                        (req, (y+1)%6, mac), (req, True, mac),
                        en.reply(other, y), en.reply((*req[:3], 2, self.idx), y),
                        en.reply((*req[:3], True, self.idx), y),
                        en.reply(req, self.bad[self.idx])]:
            with self.assertRaises(ValueError):
                self.job.submit(*message)
        self.assertEqual(self.load().used, 0)
        with self.assertRaises(FileExistsError):
            self.load(create=True)
        for kwargs in [dict(session='changed'), dict(budget=10),
                       dict(teachers=dict(reversed(list(en.KEYS.items())))),
                       dict(teachers=dict(en.KEYS, ben=b'z'*32)),
                       dict(teachers=dict(en.KEYS, ben=en.KEYS['anna']))]:
            with self.assertRaises(ValueError):
                self.load(**kwargs)

    def race(self, answers):
        barrier = Barrier(len(answers))

        def worker(y):
            job = self.load()
            message = en.reply(job.request(self.idx), y)
            barrier.wait(timeout=15)
            try:
                return job.submit(*message)
            except ValueError as exc:
                if 'stale client' not in str(exc):
                    raise
                return 'stale'

        with ThreadPoolExecutor(len(answers)) as pool:
            outcomes = list(pool.map(worker, answers))
        self.assertEqual(self.load().used, 1)
        return outcomes

    def test_simultaneous_identical_delivery(self):
        self.assertCountEqual(self.race([self.label]*4), [True, False, False, False])

    def test_competing_corrections(self):
        self.assertCountEqual(self.race([self.label, (self.label+1)%6]), [True, 'stale'])

    def test_other_index_and_return_to_original_path(self):
        # The last lesson cannot affect the choice of any later lesson.
        i = tuple(self.bad)[-1]
        changed = dict(self.bad)
        changed[i] = en.ed.swap(changed[i])
        req = self.job.request(i)
        old = en.reply(req, changed[i])
        self.job.submit(*old)
        job = self.load()
        self.assertEqual(job.result().pack(), en.ed.fit(self.data, changed).pack())
        job.submit(*en.reply(job.request(i), self.bad[i]))
        back = self.load()
        self.assertEqual(back.result().pack(), en.ed.fit(self.data, self.bad).pack())
        self.assertEqual(back.path, self.job.path)
        self.assertNotEqual(back.request(i), req)
        with self.assertRaises(ValueError):
            back.submit(*old)
        self.assertEqual(self.load().used, 2)

    def test_receipt_damage(self):
        self.job.submit(*self.first)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('UPDATE receipts SET answer=(answer+1)%6')
        with self.assertRaises(ValueError):
            self.load()

    def test_full_process_run(self):
        result = en.study(self.path.parent/'study', 0)
        self.assertEqual(result['accepted'], 27)
        first, second, third = result['revisions']
        self.assertEqual(first['head'], third['head'])
        self.assertNotEqual(first['head'], second['head'])
        self.assertEqual(second['path'], list(self.bad))
        self.assertEqual(result['teachers'], {'anna': 14, 'ben': 13})
