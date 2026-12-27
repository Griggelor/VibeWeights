"""Faults at the joint SQLite boundary and independent lexical expectations."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import permutations
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import registry11ex as lab
from vibeweights.durable11er import sign
from vibeweights.retention11eq3 import pack


class JointCourse(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.c = lab.registry(self.root)
        self.s = lab.teach(self.c)
        self.raw = lab.receipt(self.s, 0)
        self.pin = lab.pin(self.raw)

    def test_parent_ek_and_ex_are_exclusive(self):
        q = self.c.select(4, self.pin)
        self.assertEqual((q.revision, q.parent, q.base), (5, self.s.branch.base.pin, self.s.tip))
        with self.assertRaisesRegex(ValueError, 'pending selection'):
            self.c.reserve(5, 'mentor', 'ek')
        s = self.c.admit(q, self.raw)
        ask = self.c.reserve(s.revision, 'mentor', 'ek')
        with self.assertRaisesRegex(ValueError, 'pending lesson'):
            self.c.withdraw(7, self.pin)
        self.assertEqual(ask, lab.registry(self.root).read().pending)
        a = 'unknown'
        self.c.submit(ask, a, sign(lab.KEYS['mentor'], ask, a))
        s = self.c.read()
        self.assertEqual((s.members, s.used, s.parent_revision), ((), 3, 8))
        with self.assertRaisesRegex(ValueError, 'invalid selection'):
            self.c.select(8, self.pin)
        self.assertEqual(s.branch.ask('discovery', 'ton', 'calm').answer, None)

    def test_wrong_parent_and_wrong_body(self):
        other = self.root/'other'
        other.mkdir()
        foreign = lab.receipt(lab.teach(lab.registry(other), True), 0, True)
        q = self.c.select(4, lab.pin(foreign))
        with self.assertRaisesRegex(ValueError, 'unapproved receipt'):
            self.c.admit(q, self.raw)
        with self.assertRaises(ValueError):
            self.c.admit(q, foreign)
        self.assertEqual(self.c.read().selection, q)
        self.c.cancel(5)
        with self.assertRaisesRegex(ValueError, 'stale revision'):
            self.c.admit(q, foreign)
        self.assertEqual(self.c.read().members, ())

    def test_correction_keeps_previous_until_valid(self):
        s = lab.install(self.c, self.s, self.raw)
        s = lab.install(self.c, s, lab.receipt(s, 1))
        bad = lab.receipt(s, 2, topic=('ofen', 'rad', 'kranz'))
        q = self.c.select(8, lab.pin(bad), replaces=self.pin)
        with self.assertRaisesRegex(ValueError, 'overlapping anchor'):
            self.c.admit(q, bad)
        self.assertEqual(self.c.read().branch, s.branch)
        s = self.c.cancel(9)
        fixed = lab.receipt(s, 0, phrase='panne gemeldet')
        s = lab.install(self.c, s, fixed, replaces=self.pin)
        self.assertEqual(s.branch.ask('discovery', 'panne ofen gemeldet', 'calm').reason, 'withheld')
        self.assertEqual(s.branch.ask('discovery', 'probe ofen vertagt', 'calm').answer, 'assistant')
        with self.assertRaises(ValueError):
            self.c.select(s.revision, self.pin)

    def test_ancestry_alias_and_omission(self):
        # Both training sources share a transitive ancestor under different names.
        train, checks = lab.eq.lesson(lab.eq.TOPICS[0], False, 'counter')
        for side, source in ((train, 'beta'), (checks, 'gamma')):
            rows = [replace(r, origin='alias') if r.origin == source else r for r in side]
            raw = pack(self.s.branch.base, rows if side is train else train,
                       rows if side is checks else checks)
            with self.assertRaisesRegex(ValueError, 'shared ancestry'):
                lab.install(self.c, self.c.read(), raw)
            self.c.cancel(self.c.read().revision)
        other = self.root/'omitted'
        other.mkdir()
        omitted = lab.registry(other, lab.PARENTS | {'alias': ()})
        s = lab.install(omitted, lab.teach(omitted), raw)
        self.assertEqual(s.branch.ask('discovery', 'ton draussen', 'calm').answer, 'manager')
        with self.assertRaisesRegex(ValueError, 'stale request'):
            lab.registry(other).read()

    def test_source_switch_on_pending_and_active(self):
        s = lab.install(self.c, self.s, self.raw)
        independent = lab.receipt(s, 2)
        s = lab.install(self.c, s, independent)
        later = lab.receipt(s, 1)
        q = self.c.select(8, lab.pin(later))
        old = (self.c.local/'course11er.json').read_bytes()
        s = self.c.replace_source(9, 'origin', 2)
        self.assertEqual((s.members, s.selection, s.used), ((lab.pin(independent),), None, 2))
        self.assertEqual(dict(s.generations)['alpha'], 2)
        (self.c.local/'course11er.json').write_bytes(old)
        self.assertTrue(lab.registry(self.root).read().repaired)
        with self.assertRaises(ValueError):
            self.c.admit(q, later)
        for digest in (self.pin, lab.pin(independent)):
            with self.assertRaises(ValueError):
                self.c.select(10, digest)
        self.assertEqual(s.branch.ask('discovery', 'erz', 'calm').answer, 'manager')
        self.assertIsNone(s.branch.ask('discovery', 'ton', 'calm').answer)
        # Shared check source is also a dependency.
        self.assertEqual(self.c.replace_source(10, 'delta', 2).members, ())

    def test_concurrent_competing_authorizations(self):
        gate = Barrier(2)
        def select(pin):
            c = lab.registry(self.root)
            gate.wait(timeout=10)
            try:
                return c.select(4, pin)
            except ValueError as exc:
                self.assertEqual(str(exc), 'stale revision')
        with ThreadPoolExecutor(2) as pool:
            outcomes = list(pool.map(select, [self.pin, lab.pin(lab.receipt(self.s, 1))]))
        self.assertEqual(outcomes.count(None), 1)
        self.assertIn(self.c.read().selection, outcomes)
        self.assertEqual(self.c.read().revision, 5)

    def test_journal_rejects_rewritten_authorization(self):
        self.c.select(4, self.pin)
        db = sqlite3.connect(self.c.path)
        with db:
            events = json.loads(db.execute('SELECT raw FROM course').fetchone()[0])
            events[-1][2] = 'a'*64
            db.execute('UPDATE course SET raw=?', (json.dumps(events, separators=(',', ':'),
                                                                sort_keys=True).encode(),))
        db.close()
        with self.assertRaisesRegex(ValueError, 'damaged journal'):
            self.c.read()

    def test_process_loss_across_commit(self):
        q = self.c.select(4, self.pin)
        code = """
import os, sys
from pathlib import Path
import registry11ex as lab
c = lab.registry(Path(sys.argv[1]))
s = c.read()
cache = c._cache
def fail(state, events):
    result = cache(state, events)
    if state.revision == 6 and sys.argv[2] == 'before':
        os._exit(51)
    return result
c._cache = fail
c.admit(s.selection, lab.receipt(s, 0))
os._exit(52)
"""
        env = os.environ | {'PYTHONPATH': os.pathsep.join(map(str, (ROOT/'src', ROOT/'scripts')))}
        for point, expected in [('before', 51), ('after', 52)]:
            p = subprocess.run([sys.executable, '-c', code, str(self.root), point], env=env,
                               timeout=15, cwd=self.root)
            self.assertEqual(p.returncode, expected)
            s = lab.registry(self.root).read()
            if point == 'before':
                self.assertEqual((s.repaired, s.selection, s.members), (True, q, ()))
            else:
                self.assertEqual((s.selection, s.members, s.revision), (None, (self.pin,), 6))
                self.assertEqual(s.branch.ask('discovery', 'ton', 'calm').answer, 'manager')
            self.assertEqual(s.used, 2)

    def test_inert_scene_preserves_parent_and_membership(self):
        lab.install(self.c, self.s, self.raw)
        ask = self.c.reserve(6, 'mentor', 'ek')
        self.c.submit(ask, 'bakery', sign(lab.KEYS['mentor'], ask, 'bakery'))
        s = self.c.read()
        # One positive scene alone does not establish a confirmed anchor.
        self.assertEqual((s.members, s.used, s.parent_revision), ((self.pin,), 3, 4))
        self.assertEqual((s.council, s.revision), (self.s.council, 8))

    def test_renamed_unrelated_author_does_not_duplicate_head(self):
        s = lab.install(self.c, self.s, self.raw)
        alias = lab.receipt(s, 0, owner='alias')
        with self.assertRaisesRegex(ValueError, 'duplicate specialization'):
            lab.install(self.c, s, alias)
        self.assertEqual(self.c.read().members, (self.pin,))

    def test_old_parent_returns_without_automatic_reactivation(self):
        lab.install(self.c, self.s, self.raw)
        ask = self.c.reserve(6, 'delta', 'ek')
        self.c.submit(ask, 'unknown', sign(lab.KEYS['delta'], ask, 'unknown'))
        s = self.c.replace_source(8, 'delta', 2)
        self.assertEqual((s.council, s.members, s.parent_revision), (self.s.council, (), 9))
        with self.assertRaisesRegex(ValueError, 'invalid selection'):
            self.c.select(9, self.pin)

    def test_ancestor_is_not_a_teacher(self):
        with self.assertRaisesRegex(ValueError, 'unknown teacher'):
            self.c.reserve(4, 'origin', 'ek')
        q = self.c.reserve(4, 'alpha', 'ek')
        self.c.replace_source(5, 'origin', 2)
        with self.assertRaisesRegex(ValueError, 'stale request'):
            self.c.submit(q, 'bakery', sign(lab.KEYS['alpha'], q, 'bakery'))
        fresh = self.c.reserve(6, 'alpha', 'ek')
        self.assertEqual((fresh.generation, fresh.item), (2, q.item))

    def _masked(self, term):
        train, checks = lab.eq.lesson(lab.eq.TOPICS[0], False, 'counter')
        checks.append(replace(checks[2], text='rad erz draussen', term=term))
        return (lab.receipt(self.s, 1), lab.receipt(self.s, 2),
                pack(self.s.branch.base, train, checks))

    def test_masked_error_rejected_before_it_can_block_removal(self):
        rows = self._masked('assistant')
        for i, order in enumerate(permutations(rows)):
            root = self.root/str(i)
            root.mkdir()
            c = lab.registry(root)
            s = lab.teach(c)
            for j, raw in enumerate(order):
                q = c.select(s.revision, lab.pin(raw))
                if j == 0 or rows[2] not in order[:j+1]:
                    s = c.admit(q, raw)
                    continue
                with self.assertRaisesRegex(ValueError, 'cross-member regression'):
                    c.admit(q, raw)
                pending = lab.registry(root).read()
                self.assertEqual((pending.selection, pending.members), (q, s.members))
                if len(s.members) == 2:
                    if i == 0:
                        s = c.replace_source(q.revision, 'epsilon', 2)
                        self.assertEqual(dict(s.generations)['epsilon'], 2)
                    else:
                        s = c.cancel(q.revision)
                        s = c.withdraw(s.revision, lab.pin(rows[1]))
                    self.assertEqual(s.members, (lab.pin(rows[0]),))
                    self.assertIsNone(lab.registry(root).read().branch.ask('discovery', 'erz', 'calm').answer)
                break

    def test_compatible_mixture_all_subsets_survive(self):
        rows = self._masked('manager')
        observed = set()
        for i, order in enumerate(permutations(rows)):
            root = self.root/str(i)
            root.mkdir()
            c = lab.registry(root)
            s = lab.teach(c)
            for raw in order:
                s = lab.install(c, s, raw)
                observed.add(s.members)
            self.assertIsNone(s.branch.ask('discovery', 'rad erz draussen', 'calm').answer)
            s = c.replace_source(s.revision, 'epsilon', 2)
            self.assertEqual(s.members, tuple(sorted(map(lab.pin, (rows[0], rows[2])))))
            self.assertEqual(s.branch.ask('discovery', 'rad erz draussen', 'calm').answer, 'manager')
        self.assertEqual(len(observed), 7)

    def test_unadmitted_selection_can_be_authorized_again(self):
        q = self.c.select(4, self.pin)
        s = self.c.replace_source(5, 'epsilon', 2)
        self.assertIsNone(s.selection)
        fresh = self.c.select(6, self.pin)
        with self.assertRaisesRegex(ValueError, 'stale revision'):
            self.c.admit(q, self.raw)
        self.assertEqual(self.c.admit(fresh, self.raw).members, (self.pin,))

    def test_new_authorization_of_reordered_rows_is_not_source_proof(self):
        s = lab.install(self.c, self.s, self.raw)
        s = self.c.replace_source(s.revision, 'alpha', 2)
        train, checks = lab.eq.lesson(lab.eq.TOPICS[0], False, 'counter')
        reordered = pack(s.branch.base, train, checks[::-1])
        self.assertNotEqual(lab.pin(reordered), self.pin)
        with self.assertRaisesRegex(ValueError, 'invalid selection'):
            self.c.select(s.revision, self.pin)
        s = lab.install(self.c, s, reordered)
        self.assertEqual(s.members, (lab.pin(reordered),))
