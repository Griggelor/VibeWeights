import importlib.util
from contextlib import closing
from dataclasses import asdict, replace
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

from vibeweights.repair10 import repair
from vibeweights.school10 import Lesson, Proposal, School, digest

SUBJECTS = ('a', 'b', 'c')


def verify(subject, x):
    return int(x[0] > 0)


def step(model, subject, row):
    model[subject] += (row[1] - .5) * .01


def probability(model, subject, x):
    return max(.01, min(.99, .5 + model[subject] * x[0]))


def make(n, parent, changed=False):
    blocks = []
    for split in ('teach', 'probe'):
        for s in SUBJECTS:
            rows = tuple((((1 if i % 2 else -1) * (1+n/10+i/100),
                            1 if split == 'teach' else 2), int(i % 2 == 1))
                         for i in range(8))
            if changed and (n, split, s) in ((1, 'teach', 'c'), (2, 'probe', 'a')):
                rows = tuple((x, 1-y) for x, y in rows)
            blocks.append(Lesson(s, split, f'{n}-{split}-{s}', rows))
    return Proposal(parent, f'{n}-' + ('old' if changed and n in (1, 2) else 'new'), n,
                    tuple(blocks[:3]), tuple(blocks[3:]))


class RepairTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.settings = dict(course='test', subjects=SUBJECTS, initial=dict.fromkeys(SUBJECTS, 0.),
                             strategy='progress', seed=7, budget=360, limit=3)
        self.originals, self.corrected = [], []
        self.old_labels = {}
        for n in (1, 2):
            p = make(n, '', True)
            for b in p.menu + p.probes:
                for x, y in b.rows:
                    if y != verify(b.subject, x):
                        self.old_labels[(b.subject, x)] = y
        def old_check(subject, x):
            return self.old_labels.get((subject, x), verify(subject, x))
        self.old_check = old_check
        for name, old, target in [('old', True, self.originals), ('clean', False, self.corrected)]:
            with School(self.root/name, **self.settings) as school:
                for n in range(3):
                    p = make(n, school.snapshot()[1], old)
                    target.append(p)
                    school.confirm(p, current_source=lambda: p.source, authorized=digest(asdict(p)),
                                   verify=old_check if old else verify, step=step, probability=probability)
                if not old:
                    self.clean = school.snapshot(), school.history()
        self.affected = {n: (self.originals[n].source, digest(asdict(self.originals[n]))) for n in (1, 2)}
        self.kw = dict(settings=self.settings, originals=self.originals, corrected=self.corrected,
                       affected=self.affected, original_verify=old_check, verify=verify,
                       current_source=lambda n: self.corrected[n].source, step=step, probability=probability)

    def run_repair(self, **kwargs):
        kw = dict(self.kw, **kwargs)
        return repair(self.root/'old', self.root/'out', **kw)

    def test_exact_retrain_and_original_unchanged(self):
        before = (self.root/'old').read_bytes()
        result = self.run_repair()
        self.assertEqual((result['snapshot'], result['events']), self.clean)
        self.assertEqual((result['first'], result['saved'], result['replayed']), (1, 1, 2))
        self.assertEqual(before, (self.root/'old').read_bytes())
        self.assertEqual(self.originals[0].parent, self.corrected[0].parent)

    def test_rejects_bad_binding_stale_and_prefix(self):
        cases = [dict(affected={1: ('wrong', 'wrong'), 2: self.affected[2]}),
                 dict(affected={1: self.affected[1]}),
                 dict(current_source=lambda n: 'stale'),
                 dict(settings=dict(self.settings, course='other')),
                 dict(corrected=[replace(self.corrected[0], source='bad')] + self.corrected[1:]),
                 dict(originals=[replace(self.originals[0], parent='bad')] + self.originals[1:])]
        for case in cases:
            with self.subTest(case=case), self.assertRaises((ValueError, KeyError)):
                self.run_repair(**case)
            self.assertFalse((self.root/'out').exists())

    def test_corruption_and_no_clobber(self):
        target = self.root/'out'
        target.write_bytes(b'keep')
        with self.assertRaises(ValueError):
            self.run_repair()
        self.assertEqual(target.read_bytes(), b'keep')
        target.unlink()
        with closing(sqlite3.connect(self.root/'old')) as db, db:
            db.execute("UPDATE lessons10 SET model='{}' WHERE n=2")
        with self.assertRaises(ValueError):
            self.run_repair()
        self.assertFalse(target.exists())

    def test_invalidation_during_replay_leaves_no_output(self):
        calls = 0
        def live(n):
            nonlocal calls
            calls += 1
            return 'revoked' if calls > 4 else self.corrected[n].source
        with self.assertRaises(ValueError):
            self.run_repair(current_source=live)
        self.assertFalse((self.root/'out').exists())
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ['clean', 'old'])

    @unittest.skipUnless(importlib.util.find_spec('torch'), 'RevisionBook requires torch')
    def test_revision_book_withdrawal_aborts_fork(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
        try:
            import trial_bridge10 as bridge
        finally:
            sys.path.pop(0)
        with bridge.KnowledgeLedger(self.root/'facts') as ledger:
            book = bridge.RevisionBook(ledger, 'school')
            revisions = bridge.publish(book, self.corrected[2])
            archive = bridge.compact_evidence(book, tick=1)
            token = bridge.source(book, archive, revisions, 1)
            corrected = list(self.corrected)
            corrected[2] = replace(corrected[2], source=token)
            calls = 0
            def live(n):
                nonlocal calls
                if n != 2:
                    return corrected[n].source
                calls += 1
                if calls == 2:
                    book.withdraw(revisions[-1], tick=2)
                return bridge.source(book, archive, revisions, 1 if calls == 1 else 2)
            with self.assertRaisesRegex(ValueError, 'stale'):
                self.run_repair(corrected=corrected, current_source=live)
            self.assertFalse((self.root/'out').exists())


if __name__ == '__main__':
    unittest.main()
