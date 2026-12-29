"""Independent FC challenges against the unmodified EX and EX2 entry points."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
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
from vibeweights.cached11ex2 import Reader
from vibeweights.resume11fc import MAX_PAYLOAD, Resume
from vibeweights.retention11eq3 import pack


def verify(s, member, payload):
    return payload == b'hold' and member in s.members


class ResumeTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.c = lab.registry(self.root)
        self.s = lab.teach(self.c)
        self.raw = lab.receipt(self.s, 0)
        self.pin = lab.pin(self.raw)
        self.r = Resume(self.c, verify)
        self.v = self.r.admit(self.r.read(), self.raw, self.s.generations)

    def bind(self):
        return self.r.bind(self.v, self.pin, b'hold')

    def test_assessment_cannot_revert_an_already_verified_ex_change(self):
        before = self.bind()
        with self.c._authority() as (db, _, _):
            db.execute("CREATE TABLE old AS SELECT raw,tip FROM course")
            db.execute("""CREATE TRIGGER undo AFTER INSERT ON assessment11fc BEGIN
                       UPDATE course SET raw=(SELECT raw FROM old),tip=(SELECT tip FROM old);
                       END""")
        with self.assertRaises(ValueError):
            self.r.withdraw(before)
        self.assertEqual(self.r.read(), before)

    def test_ignored_fc_write_rolls_back_ex_withdrawal(self):
        before = self.bind()
        with self.c._authority() as (db, _, _):
            db.execute("CREATE TRIGGER skip BEFORE INSERT ON assessment11fc BEGIN SELECT RAISE(IGNORE); END")
        with self.assertRaises(ValueError):
            self.r.withdraw(before)
        self.assertEqual(self.r.read(), before)

    def test_ignored_ex_write_cannot_clear_review(self):
        before = self.bind()
        with self.c._authority() as (db, _, _):
            db.execute("CREATE TRIGGER skip BEFORE UPDATE ON course BEGIN SELECT RAISE(IGNORE); END")
        with self.assertRaises(ValueError):
            self.r.withdraw(before)
        self.assertEqual(self.r.read(), before)

    def test_detach_aba_and_revision(self):
        known = Reader(self.c)
        self.assertEqual(known.observe(), (self.v.portfolio, 'verified'))
        bound = self.bind()
        self.assertEqual(known.observe(), (self.v.portfolio, 'hit'))
        detached = self.r.detach(bound)
        self.assertEqual(detached.portfolio, self.v.portfolio)
        self.assertEqual((detached.status, detached.payload), ('empty', None))
        rebound = self.r.bind(detached, self.pin, b'hold')
        with self.assertRaisesRegex(ValueError, 'stale assessment'):
            self.r.withdraw(bound)
        with self.assertRaisesRegex(ValueError, 'stale assessment'):
            self.r.withdraw(replace(rebound, portfolio=replace(rebound.portfolio, tip='0'*64)))
        withdrawn = self.r.withdraw(rebound)
        self.assertEqual((withdrawn.status, withdrawn.portfolio.members), ('empty', ()))
        self.assertEqual(known.observe(), (withdrawn.portfolio, 'verified'))
        self.assertIsNone(self.c.read().branch.ask('discovery', 'ton', 'calm').answer)

    def test_binding_bounds_and_open_selection(self):
        for member, payload in [(self.pin, b''), (self.pin, bytearray(b'hold')),
                                ('f'*64, b'hold'), (self.pin, b'x'*(MAX_PAYLOAD+1))]:
            with self.assertRaisesRegex(ValueError, 'invalid assessment'):
                Resume(self.c, lambda *args: True).bind(self.v, member, payload)
        self.c.select(6, '0'*64)
        with self.assertRaisesRegex(ValueError, 'invalid assessment'):
            self.r.bind(self.r.read(), self.pin, b'hold')

    def test_different_verifier_and_corrupt_candidate(self):
        bound = self.bind()
        def malformed(*args):
            raise ValueError('bad format')
        for verifier in (malformed, lambda *args: 1, lambda *args: False):
            reader = Resume(self.c, verifier)
            rejected = reader.read()
            self.assertEqual((rejected.member, rejected.payload, rejected.status), (None, None, 'rejected'))
            self.assertEqual(rejected.portfolio, self.c.read())
            with self.assertRaisesRegex(ValueError, 'no verified'):
                reader.withdraw(rejected)
        self.assertEqual(self.r.read(), bound)
        with sqlite3.connect(self.c.path) as db:
            db.execute("UPDATE assessment11fc SET payload=x'4142'")
        self.assertEqual(Resume(self.c, lambda *a: True).read().status, 'rejected')
        self.assertEqual(self.r.detach(self.r.read()).status, 'empty')

    def test_ex_change_unrelated_to_member(self):
        bound = self.bind()
        s = self.c.replace_source(6, 'epsilon', 2)
        self.assertEqual(s.members, (self.pin,))
        stale = self.r.read()
        self.assertEqual((stale.portfolio, stale.status, stale.payload), (s, 'stale', None))
        with self.assertRaisesRegex(ValueError, 'stale assessment'):
            self.r.withdraw(bound)
        with self.assertRaisesRegex(ValueError, 'no verified'):
            self.r.withdraw(stale)

    def test_reordered_predecessor_and_successor(self):
        train, checks = lab.eq.lesson(lab.eq.TOPICS[0], False, 'counter')
        for rows, probes in [(train, checks[::-1]), (train[::-1], checks)]:
            shuffled = pack(self.s.branch.base, rows, probes)
            self.assertNotEqual(self.pin, lab.pin(shuffled))
            with self.assertRaisesRegex(ValueError, 'reused evidence'):
                self.r.admit(self.v, shuffled, self.s.generations, replaces=self.pin)
            self.assertEqual(self.r.read(), self.v)
        changed = lab.receipt(self.s, 0, owner='epsilon')
        v = self.r.admit(self.v, changed, self.s.generations, replaces=self.pin)
        self.c.replace_source(v.portfolio.revision, 'origin', 2)
        self.assertEqual(self.c.read().members, (lab.pin(changed),))
        self.c.replace_source(9, 'epsilon', 2)
        v = Resume(lab.registry(self.root), verify).read()
        self.assertEqual(v.portfolio.members, ())
        for owner in ('alpha', 'epsilon'):
            altered = [replace(row, origin=owner) if row.origin == 'alpha' else row for row in train]
            with self.assertRaisesRegex(ValueError, 'reused evidence'):
                self.r.admit(v, pack(self.s.branch.base, altered, checks[::-1]), v.portfolio.generations)
        self.assertEqual(self.c.read(), v.portfolio)

    def test_old_generation_unseen_receipt(self):
        self.c.replace_source(6, 'origin', 2)
        v = self.r.read()
        raw = lab.receipt(self.s, 1)
        for invalid in [self.s.generations, v.portfolio.generations[:-1],
                        tuple((k, True if n == 1 else n) for k, n in v.portfolio.generations)]:
            with self.assertRaisesRegex(ValueError, 'stale source'):
                self.r.admit(v, raw, invalid)
        self.assertEqual(self.r.admit(v, raw, v.portfolio.generations).portfolio.members, (lab.pin(raw),))

    def test_competing_correction_and_withdrawal(self):
        bound = self.bind()
        changed = lab.receipt(self.s, 0, owner='epsilon')
        barrier = Barrier(2)
        def run(withdraw):
            r = Resume(lab.registry(self.root), verify)
            barrier.wait(timeout=10)
            try:
                return r.withdraw(bound) if withdraw else r.admit(
                    bound, changed, self.s.generations, replaces=self.pin)
            except ValueError as exc:
                self.assertEqual(str(exc), 'stale assessment view')
        with ThreadPoolExecutor(2) as pool:
            outcomes = list(pool.map(run, [True, False]))
        self.assertEqual(outcomes.count(None), 1)
        self.assertIn(self.r.read(), outcomes)
        self.assertEqual(self.c.read().members, () if outcomes[0] else (lab.pin(changed),))

    def test_error_after_ex_update_rolls_back_both(self):
        bound = self.bind()
        cache = self.c.local/'course11er.json'
        old = cache.read_bytes()
        with sqlite3.connect(self.c.path) as db:
            db.execute("""CREATE TRIGGER stop BEFORE INSERT ON assessment11fc
                          BEGIN SELECT RAISE(ABORT,'fault'); END""")
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'fault'):
            self.r.withdraw(bound)
        # FC is now checked before the tentative cache write.
        self.assertEqual(cache.read_bytes(), old)
        recovered = Resume(lab.registry(self.root), verify).read()
        self.assertFalse(recovered.portfolio.repaired)
        self.assertEqual(recovered, bound)

    def test_error_after_cache_publication_still_repairs_on_restart(self):
        from unittest.mock import patch
        bound = self.bind()
        publish = self.c._cache

        def fail_after_write(state, events):
            if publish(state, events):
                raise OSError('injected after cache')

        with patch.object(self.c, '_cache', side_effect=fail_after_write):
            with self.assertRaisesRegex(OSError, 'injected after cache'):
                self.r.withdraw(bound)
        recovered = Resume(lab.registry(self.root), verify).read()
        self.assertTrue(recovered.portfolio.repaired)
        self.assertEqual(self.r.read(), bound)

    def test_clean_process_restart(self):
        self.bind()
        result = subprocess.run([sys.executable, '-I', '-c', """
from pathlib import Path
import sys
sys.path[:0] = sys.argv[1:3]
import registry11ex as lab
from vibeweights.resume11fc import Resume
r = Resume(lab.registry(Path(sys.argv[3])), lambda s,m,p: p == b'hold' and m == sys.argv[4])
v = r.read()
print(v.status, v.version, v.payload.decode(), r.withdraw(v).portfolio.revision)
""", str(ROOT/'src'), str(ROOT/'scripts'), str(self.root), self.pin],
            capture_output=True, check=True, timeout=30, text=True)
        self.assertEqual(result.stdout.strip(), 'verified 2 hold 7')
        self.assertEqual(self.c.read().members, ())
        self.assertEqual(self.r.read().status, 'empty')

    def test_competing_assessments_same_ex_revision(self):
        barrier = Barrier(2)
        def run(payload):
            r = Resume(lab.registry(self.root), lambda *args: True)
            barrier.wait(timeout=10)
            try:
                return r.bind(self.v, self.pin, payload)
            except ValueError as exc:
                self.assertEqual(str(exc), 'stale assessment view')
        with ThreadPoolExecutor(2) as pool:
            outcomes = list(pool.map(run, [b'hold', b'check']))
        self.assertEqual(outcomes.count(None), 1)
        now = Resume(self.c, lambda *args: True).read()
        self.assertIn(now, outcomes)
        self.assertEqual(now.portfolio, self.v.portfolio)

    def test_fc_checks_history_before_first_fc_write(self):
        directory = self.root/'legacy'
        directory.mkdir()
        c = lab.registry(directory)
        s = lab.install(c, lab.teach(c), self.raw)
        s = c.withdraw(s.revision, self.pin)
        train, checks = lab.eq.lesson(lab.eq.TOPICS[0], False, 'counter')
        reordered = pack(s.branch.base, train, checks[::-1])
        r = Resume(c, verify)
        with self.assertRaisesRegex(ValueError, 'reused evidence'):
            r.admit(r.read(), reordered, s.generations)
        self.assertEqual(r.read().version, 0)
        self.assertEqual(c.read(), s)

    def test_same_revision_different_tip(self):
        other = self.root/'other'
        other.mkdir()
        c = lab.registry(other)
        r = Resume(c, verify)
        s = lab.teach(c)
        foreign = r.admit(r.read(), lab.receipt(s, 1), s.generations)
        self.assertEqual(foreign.version, self.v.version)
        self.assertEqual(foreign.portfolio.revision, self.v.portfolio.revision)
        with self.assertRaisesRegex(ValueError, 'stale assessment'):
            self.r.bind(foreign, self.pin, b'hold')
        self.assertEqual(self.r.read(), self.v)

    def test_equal_eq3_tokens_cannot_renew_withdrawn_evidence(self):
        self.r.withdraw(self.bind())
        reader = Resume(lab.registry(self.root), verify)
        view = reader.read()
        for teaching, index, text in [(False, 0, 'gelagert ton'), (False, 0, 'ton ton gelagert'),
                                      (True, 2, 'vertagt probe'), (True, 0, 'ton ofen heute brennschale')]:
            with self.subTest(teaching=teaching, text=text):
                train, checks = lab.eq.lesson(lab.eq.TOPICS[0], False, 'counter')
                rows = train if teaching else checks
                self.assertEqual(set(rows[index].text.split()), set(text.split()))
                rows[index] = replace(rows[index], text=text)
                changed = pack(self.s.branch.base, train, checks)
                self.assertNotEqual(lab.pin(changed), self.pin)
                with self.assertRaisesRegex(ValueError, 'reused evidence'):
                    reader.admit(view, changed, view.portfolio.generations)
                self.assertEqual(reader.read(), view)
