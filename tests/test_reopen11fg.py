from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from scripts import reopen11fg as study
from vibeweights.assess11fa import pin
from vibeweights.reopen11fg import Event, Reliability, Vault


FIRST = Event('first','news',11,False)


class ReopenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p,state,_ = study.fa.history('stable',216)
        cls.case, = study.notices(216,'routine',p,state)
        cls.p = p
        cls.basis = study.open_case(p,cls.case)
        cls.policy = Reliability.fit([(False,(('first',False),('second',False)))]*10+
                                     [(True,(('first',True),('second',True)))]*20)

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.v = Vault(root/'host',root/'work',self.basis,self.policy)
        self.v.create()

    def test_unwritten_observation_not_reported_as_held(self):
        from contextlib import closing
        with closing(self.v._connect()) as db, db:
            db.execute("CREATE TRIGGER skip BEFORE UPDATE ON heads BEGIN SELECT RAISE(IGNORE); END")
        with self.assertRaises(ValueError):
            self.v.append(self.basis,FIRST)
        self.assertEqual(self.v.read(),self.basis)

    def test_unwritten_closure_cannot_start(self):
        from contextlib import closing
        with closing(self.v._connect()) as db, db:
            db.execute("CREATE TRIGGER skip BEFORE INSERT ON heads BEGIN SELECT RAISE(IGNORE); END")
        v = Vault(self.v.host,self.v.work,replace(self.basis,closed=9),self.policy)
        with self.assertRaises(ValueError):
            v.create()
        with self.assertRaises(ValueError):
            v.read()

    def test_only_a_new_independent_observation_can_reopen(self):
        self.assertFalse(self.policy.hold(self.basis))
        for event in (replace(FIRST,evidence='original'),replace(FIRST,observed=10),
                      replace(FIRST,source='echo'),replace(FIRST,source='complaint'),
                      replace(FIRST,source='missing')):
            with self.assertRaises(ValueError):
                self.v.append(self.basis,event)
        self.assertEqual(self.v.read(),self.basis)
        current = self.v.append(self.basis,FIRST)
        self.assertTrue(self.policy.hold(current))
        self.assertEqual(current.ask(self.p,self.policy,study.ep.SCOPE,
                         study.ep.ROOTS[self.case.world],self.case.cue).reason,'new-evidence')
        for i,w in enumerate(study.ep.WORLDS):
            answer = current.ask(self.p,self.policy,study.ep.SCOPE,study.ep.ROOTS[w],'old')
            self.assertEqual(answer.answer,study.ep.TERMS[i%2])
        with self.assertRaises(ValueError):
            current.ask(self.p.remove(self.case.world),self.policy,study.ep.SCOPE,'a','old')

    def test_no_alias_or_replay_after_withdrawal(self):
        a = self.v.append(self.basis,FIRST)
        for event in (Event('copy','other',12,False), Event('second','news',12,True),
                      Event('first','new',12,None,'wrong')):
            with self.assertRaises(ValueError):
                self.v.append(a,event)
        b = self.v.append(a,Event('first','drop',14,None,'news'))
        self.assertFalse(self.policy.hold(b))
        with self.assertRaises(ValueError):
            self.v.append(b,Event('copy','delayed',13,False))
        with self.assertRaises(ValueError):
            self.v.append(b,replace(FIRST,observed=16))
        # A complete release closes the window even for unseen sources.
        with self.assertRaises(ValueError):
            self.v.append(b,Event('second','new',12,False))
        c = self.v.append(b,Event('second','new',15,True))
        self.assertEqual(len(c.active()),1)
        self.assertFalse(self.policy.hold(c))

    def test_revision_and_unavailable_source(self):
        a = self.basis.advance(0,FIRST)
        with self.assertRaises(ValueError):
            a.advance(True,Event('second','b',12,False))
        b = a.advance(1,Event('first','correction',12,True))
        self.assertEqual([x.evidence for x in b.active()],['correction'])
        with self.assertRaises(ValueError):
            b.advance(2,Event('first','drop',13,None,'news'))
        with self.assertRaises(ValueError):
            self.policy.hold(self.basis.advance(0,Event('copy','a',12,True)))
        with self.assertRaises(ValueError):
            study.open_case(self.p,replace(self.case,status='pending'))

    def test_foreign_basis_and_recomputed_digest(self):
        current = self.v.append(self.basis,FIRST)
        raw = current.pack()
        for other in (replace(self.basis,closed=9), replace(self.basis,complaint='other')):
            with self.assertRaises(ValueError):
                other.restore(raw,pin(raw))
        with self.assertRaises(ValueError):
            self.basis.restore(raw+b' ',pin(raw+b' '))
        with self.assertRaises(ValueError):
            self.basis.restore(self.basis.pack(),pin(raw))

    def test_restoring_work_objects_cannot_rewind_host(self):
        child = self.v.append(self.basis,FIRST)
        current = self.v.work/pin(child.pack())
        original = current.read_bytes()
        current.write_bytes(self.basis.pack())
        with self.assertRaises(ValueError):
            self.v.read()
        current.unlink()
        with self.assertRaises(ValueError):
            self.v.read()
        current.write_bytes(original)
        self.assertEqual(self.v.read(),child)
        with self.assertRaises(sqlite3.IntegrityError):
            self.v.create()

    def test_competing_writers_and_stale_parent(self):
        def commit(event):
            try:
                return self.v.append(self.basis,event)
            except ValueError:
                return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(commit,[FIRST,Event('second','other',12,True)]))
        self.assertEqual(outcomes.count(None),1)
        self.assertIn(self.v.read(),outcomes)
        self.assertEqual(self.v.read().revision,1)

    def test_failure_after_writing_snapshot_preserves_tip(self):
        write = self.v._write
        def abort(t):
            write(t)
            raise OSError('injected')
        self.v._write = abort
        with self.assertRaises(OSError):
            self.v.append(self.basis,FIRST)
        self.assertEqual(self.v.read(),self.basis)
        self.v._write = write
        self.assertEqual(self.v.append(self.basis,FIRST),self.v.read())

    def test_all_phases_in_fresh_processes(self):
        results = study.sessions(self.p,self.case,(('first',False),('second',True)),self.policy)
        self.assertEqual([x[0] for x in results],list(range(5)))
        self.assertEqual(results[0][2:],results[-1][2:])
        self.assertNotEqual(results[0][1],results[-1][1])
        self.assertIsNone(results[1][2])
        self.assertEqual(results[3][2:],results[-1][2:])

    def test_exact_cost_boundary_keeps_the_answer(self):
        # Four errors, four successes. For each witness the probability
        # of yes is 2/6 given success and 1/6 given error. Odds = 1*2*2.
        outcomes = [(False,False)]*4 + [(True,False)]*3 + [(True,True)]
        examples = [(a,(('first',v),('second',v))) for a,v in outcomes]
        one = self.basis.advance(0,Event('first','one',11,True))
        both = one.advance(1,Event('second','two',12,True))
        args = study.ep.SCOPE,study.ep.ROOTS[self.case.world],self.case.cue
        expected = self.p.ask(*args,*study.ep.TERMS)
        self.assertIsNotNone(expected.answer)
        # Additional resolved cases without votes change only the prior.
        for extra,hold in [([(False,())],True),([],False),([(True,())],False)]:
            with self.subTest(extra=extra):
                policy = Reliability.fit(examples+extra)
                actual = both.ask(self.p,policy,*args)
                self.assertEqual(actual.answer,None if hold else expected.answer)

    def test_likelihoods_use_direction_not_only_accuracy(self):
        poor = Reliability.fit([(False,(('first',True),))]*10+
                               [(True,(('first',False),))]*10)
        self.assertFalse(poor.hold(self.basis.advance(0,FIRST)))
        with self.assertRaises(ValueError):
            Reliability.fit([(True,(('first',False),('first',False)))])

    def test_out_of_order_within_an_open_window(self):
        later = self.basis.advance(0,replace(FIRST,observed=25))
        both = later.advance(1,Event('second','other',12,True))
        self.assertEqual(len(both.active()),2)

    def test_live_reader_uses_one_pinned_policy_and_latest_tip(self):
        args = (self.p,study.ep.SCOPE,study.ep.ROOTS[self.case.world],self.case.cue)
        old = self.v.ask(*args)
        child = self.v.append(self.basis,FIRST)
        self.assertEqual(self.v.ask(*args).reason,'new-evidence')
        changed = Vault(self.v.host,self.v.work,self.basis,replace(self.policy,prior=(0,100)))
        with self.assertRaises(ValueError):
            changed.ask(*args)
        self.v.append(child,Event('first','drop',25,None,'news'))
        self.assertEqual(self.v.ask(*args),old)

    def test_separate_protected_location_and_complete_paths(self):
        with self.assertRaises(ValueError):
            Vault(self.v.work/'host',self.v.work,self.basis,self.policy)
        with self.assertRaises(ValueError):
            replace(self.basis,paths=(('complaint',()),('echo',())))

    def test_abort_before_publication_leaves_no_partial_object(self):
        from unittest.mock import patch
        before = list(self.v.work.iterdir())
        with patch('vibeweights.reopen11fg.os.fsync',side_effect=OSError('injected')):
            with self.assertRaises(OSError):
                self.v.append(self.basis,FIRST)
        self.assertEqual(list(self.v.work.iterdir()),before)
        self.assertEqual(self.v.read(),self.basis)
        self.assertEqual(self.v.append(self.basis,FIRST),self.v.read())

    def test_uncalibrated_evidence_cannot_poison_current_answers(self):
        with self.assertRaises(ValueError):
            self.v.append(self.basis,Event('copy','new',12,False))
        self.assertEqual(self.v.read(),self.basis)
