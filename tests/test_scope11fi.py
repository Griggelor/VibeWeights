"""Adversarial checks on live EX/FC journals. Only temporary synthetic data."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from scripts import scope11fi as study
from vibeweights.assess11fa import Head, pin
from vibeweights.scope11fi import Scope


class ScopeTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.head = Head.unpack(study.HEAD.read_bytes(), study.EXPECTED)
        self.reg, self.group, self.gate, self.v = study.setup(self.root, False, self.head)
        self.a, self.b = self.group
        self.scope = Scope(self.group)
        self.start = self.scope.read(self.reg)

    def test_scope_and_course_must_commit_together(self):
        before = self.scope.bind(self.reg, self.start)
        with self.reg._authority() as (db, _, _):
            db.execute("""CREATE TRIGGER affect_course AFTER INSERT ON scope11fi BEGIN
                       UPDATE course SET raw=X'5B5D';
                       END""")
        with self.assertRaises(ValueError):
            self.scope.detach(self.reg, before)
        self.assertEqual(self.scope.read(self.reg), before)

    def test_ignored_release_cannot_claim_success(self):
        before = self.scope.bind(self.reg, self.start)
        with self.reg._authority() as (db, _, _):
            db.execute("CREATE TRIGGER skip BEFORE INSERT ON scope11fi BEGIN SELECT RAISE(IGNORE); END")
        with self.assertRaises(ValueError):
            self.scope.detach(self.reg, before)
        self.assertEqual(self.scope.read(self.reg), before)

    def test_group_reversed_targeted_keep_release_and_detach(self):
        before = self.reg.read()
        both = self.scope.bind(self.reg, self.start)
        self.assertEqual(Scope(self.group[::-1]).read(self.reg), both)
        self.assertEqual([study.ask(both, t).reason for t in ('ton', 'rad')], ['review']*2)
        cleared = replace(self.a, case=replace(self.a.case, status='withdrawn'))
        partial = Scope((cleared, self.b))
        one = partial.bind(self.reg, both)
        self.assertEqual(study.ask(one, 'ton').answer, 'manager')
        self.assertEqual(study.ask(one, 'rad').reason, 'review')
        self.assertEqual(study.ask(one, 'ton rad').reason, 'conflict')
        self.assertEqual(self.scope.read(self.reg).status, 'rejected')
        released = partial.detach(self.reg, one)
        self.assertEqual(self.reg.read(), before)
        self.assertEqual(study.ask(released, 'rad'), study.ask(before.branch, 'rad'))
        again = self.scope.bind(self.reg, released)
        with self.assertRaises(ValueError):
            self.scope.detach(self.reg, both)
        self.assertEqual(self.scope.read(self.reg), again)

    def test_bad_lineage_duplicate_active_and_phantom_withdrawals(self):
        with self.assertRaises(ValueError):
            Scope((self.a, self.a))
        with self.assertRaises(ValueError):
            Scope(withdrawn=(self.a.member,)*2)
        bound = self.scope.bind(self.reg, self.start)
        forged = replace(self.b, complainant='alias', inspector='alpha')
        for bad in (Scope((self.a, forged)), Scope(withdrawn=(self.a.member,)),
                    Scope(withdrawn=('0'*64,)), Scope()):
            with self.assertRaises(ValueError):
                bad.bind(self.reg, bound)
        self.assertEqual(self.scope.read(self.reg), bound)

    def test_real_fc_withdrawal_empty_membership_and_individual_release(self):
        after = self.gate.withdraw(self.a.bind(self.reg, self.v))
        self.reg.withdraw(after.portfolio.revision, self.b.member)
        both = Scope(withdrawn=(self.b.member, self.a.member))
        guard = both.bind(self.reg, both.read(self.reg))
        self.assertEqual(guard.portfolio.members, ())
        for t in ('ofen brennschale', 'rad wind', 'ton ofen', 'generatorwelle ofen'):
            self.assertEqual(study.ask(guard, t).reason, 'open_scope')
        one = Scope(withdrawn=(self.b.member,))
        partial = one.bind(self.reg, guard)
        self.assertEqual(study.ask(partial, 'ton ofen').answer, 'assistant')
        self.assertEqual(study.ask(partial, 'rad ofen').reason, 'open_scope')
        self.assertEqual(one.observe(self.reg, 'discovery', 'rad ofen', 'calm'),
                         (study.ask(partial, 'rad ofen'), 'verified'))

    def test_source_change_and_correction_are_not_withdrawals(self):
        new = study.lab.receipt(self.v.portfolio, 0, phrase='warten beendet')
        corrected = self.gate.admit(self.v, new, self.v.portfolio.generations, replaces=self.a.member)
        self.reg.replace_source(corrected.portfolio.revision, 'origin', 2)
        for key in (self.a.member, self.b.member, pin(new)):
            scope = Scope(withdrawn=(key,))
            with self.assertRaises(ValueError):
                scope.bind(self.reg, scope.read(self.reg))

    def test_new_parent_rejects_old_pin_and_stale_answers(self):
        s = self.reg.withdraw(self.start.portfolio.revision, self.a.member)
        scope = Scope(withdrawn=(self.a.member,))
        bound = scope.bind(self.reg, scope.read(self.reg))
        self.reg.replace_source(s.revision, 'mentor', 2)
        current = scope.read(self.reg)
        self.assertEqual(current.status, 'stale')
        with self.assertRaises(ValueError):
            study.ask(current, 'rad ton')
        with self.assertRaisesRegex(ValueError, 'stale scope revision'):
            scope.bind(self.reg, bound)
        with self.assertRaisesRegex(ValueError, 'not withdrawn under current parent'):
            scope.bind(self.reg, current)

    def test_preexisting_denials_operator_and_out_of_scope(self):
        self.reg.withdraw(self.start.portfolio.revision, self.a.member)
        scope = Scope(withdrawn=(self.a.member,))
        guard = scope.bind(self.reg, scope.read(self.reg))
        for t in ('rad auftrag storniert ton', 'kein rad ton', 'ton wind ofen', 'radarton rad'):
            self.assertEqual(study.ask(guard, t), study.ask(guard.portfolio.branch, t))
        with self.assertRaises(ValueError):
            guard.ask('foreign', 'ton rad', 'calm')

    def test_competing_fc_and_fi_slots_no_automatic_revival(self):
        bound = self.scope.bind(self.reg, self.start)
        single = self.a.bind(self.reg, self.v)
        current = self.scope.read(self.reg)
        self.assertEqual(current.status, 'rejected')
        with self.assertRaises(ValueError):
            self.scope.bind(self.reg, current)
        self.gate.detach(single)
        self.assertEqual(self.scope.read(self.reg).status, 'rejected')
        with self.assertRaises(ValueError):
            self.scope.bind(self.reg, bound)

    def test_two_writers_same_revision(self):
        def write(review):
            try:
                return Scope((review,)).bind(study.lab.registry(self.root), self.start)
            except ValueError as exc:
                if str(exc) != 'stale scope revision':
                    raise
        with ThreadPoolExecutor(2) as pool:
            winners = [v for v in pool.map(write, self.group) if v]
        self.assertEqual(len(winners), 1)
        self.assertEqual(winners[0].version, 1)

    def test_corruption_and_refused_update_leave_ex_authoritative(self):
        bound = self.scope.bind(self.reg, self.start)
        with self.reg._authority() as (db, _, _):
            db.execute("CREATE TRIGGER stop BEFORE INSERT ON scope11fi BEGIN SELECT RAISE(ABORT,'stop'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.scope.detach(self.reg, bound)
        self.assertEqual(self.scope.read(self.reg), bound)
        with self.reg._authority() as (db, _, _):
            db.execute("UPDATE scope11fi SET payload=X''")
        with self.assertRaises(ValueError):
            self.scope.read(self.reg)
        self.assertEqual(self.reg.read(), self.start.portfolio)

    def test_restart_repaired_cache(self):
        raw = study.third(self.start.portfolio, 0)
        v = self.gate.admit(self.v, raw, self.v.portfolio.generations)
        self.reg.withdraw(v.portfolio.revision, pin(raw))
        scope = Scope(self.group, (pin(raw),))
        bound = scope.bind(self.reg, scope.read(self.reg))
        (self.reg.local/'course11er.json').write_bytes(b'old')
        recovered = scope.read(study.lab.registry(self.root))
        self.assertTrue(recovered.portfolio.repaired)
        self.assertEqual(study.fingerprint(recovered), study.fingerprint(bound))

    def test_partial_new_expert_and_both_possible_meanings(self):
        with TemporaryDirectory() as tmp:
            report = study.trial(Path(tmp), True, self.head)
        self.assertEqual(report['scores']['protected']['cleared_lost'], 16)
        self.assertEqual(report['scores']['released']['open_wrong'], 16)
        self.assertEqual(report['successor']['guarded'], 8)

    def test_new_curriculum_has_no_previous_or_evaluation_contexts(self):
        import json
        def contexts(raw):
            rows = json.loads(raw)
            return {frozenset(r[0].split()) for r in rows['training'] + rows['checks']}
        new = study.successor(self.v.portfolio.branch.base, 'assistant', 'manager')
        previous = contexts(self.a.raw) | contexts(self.b.raw)
        probes = study.MIXED + study.CONTROL + ('ton morgen', 'glasur draussen', 'brennschale morgen')
        self.assertFalse(contexts(new) & (previous | {frozenset(t.split()) for t in probes}))

    def test_pending_and_abandoned_selection_invalidate_snapshot(self):
        bound = self.scope.bind(self.reg, self.start)
        selection = self.reg.select(bound.portfolio.revision, 'f'*64)
        pending = self.scope.read(self.reg)
        self.assertEqual(pending.status, 'stale')
        with self.assertRaises(ValueError):
            self.scope.bind(self.reg, pending)
        self.reg.cancel(selection.revision)
        self.assertEqual(self.scope.read(self.reg).status, 'stale')
        with self.assertRaises(ValueError):
            self.scope.bind(self.reg, bound)
