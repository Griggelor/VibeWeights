from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts import adapt11fl as study
from vibeweights.adapt11fl import Panel, RecoverableVault
from vibeweights.reopen11fg import Event


class AdaptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p,state,_ = study.fg.fa.history('stable',216)
        cls.case, = study.fg.notices(216,'routine',p,state)
        cls.parent = p
        cls.names = ('first','second')
        cls.basis = study.fg.open_case(p,cls.case)
        cls.panel = Panel.before([[(a,(('first',a),('second',not a)))
                                   for a in [True,False]*8]],cls.names)

    def test_expiry_tie_and_future_rows(self):
        old = [(False,(('first',False),('second',True)))]*5
        fresh = [(False,(('first',True),('second',False)))]
        log = [old]+[fresh]*4
        panel = Panel.before(log,self.names)
        log.append(old)
        self.assertEqual((panel.overall,panel.recent),self.names)
        self.assertEqual(panel.policy.prior,(4,0))
        self.assertEqual(Panel.before([old[:1],fresh],self.names).overall,'first')
        self.assertEqual(Panel.before(log,self.names).recent,'first')

    def test_new_voice_has_no_weight_then_learns(self):
        old = [(a,(('first',a),('second',a))) for a in [True,False]*4]
        names = ('first','newcomer')
        recent = [(a,(('first',not a),('newcomer',a))) for a in [True,False]*8]
        panel = Panel.before([old],names)
        after = Panel.before([old,recent],names)
        self.assertEqual(panel.recent,'first')
        self.assertEqual(after.recent,'newcomer')
        for verdict in [True,False]:
            live = study.observe(self.parent,self.case,names,(True,verdict),False)
            self.assertFalse(panel.hold(live))
            self.assertEqual(after.hold(live),not verdict)

    def test_cold_start_and_payment_only_on_conflict(self):
        cold = Panel.before([],self.names)
        for initial in (False,True):
            same = study.observe(self.parent,self.case,self.names,(initial,initial),False)
            self.assertEqual(cold.hold(same),not initial)
            self.assertEqual(cold.controls(same,self.fail)[1],0)
            conflict = study.observe(self.parent,self.case,self.names,(initial,not initial),False)
            calls = []
            result,paid = cold.controls(conflict,lambda:calls.append(1) or not initial)
            self.assertEqual((paid,calls,result['paid']),(1,[1],not initial))
            with self.assertRaises(ValueError):
                cold.controls(conflict,lambda:1)

    def test_shared_ancestor_and_incomplete_input(self):
        a,b = [study.observe(self.parent,self.case,self.names,(False,True),kin)
               for kin in (False,True)]
        self.assertEqual(a,b)
        with self.assertRaisesRegex(ValueError,'overlapping'):
            a.advance(2,Event('sibling','renamed',15,True))
        with self.assertRaises(ValueError):
            self.panel.hold(a.advance(2,Event('first','drop',16,None,'v0')))
        with self.assertRaises(ValueError):
            Panel.before([],('first','first'))

    def test_recovery_is_pinned_idempotent_and_non_destructive(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            v = RecoverableVault(root/'h',root/'w',self.basis,self.panel.policy)
            current = v.append(v.create(),Event('first','vote',11,False))
            released = v.append(current,Event('first','gone',12,None,'vote'))
            file = v.work/study.pin(released.pack())
            file.write_bytes(b'damaged')
            with self.assertRaises(ValueError):
                v.recover(released.pack())
            self.assertEqual(file.read_bytes(),b'damaged')
            file.unlink()
            changed = RecoverableVault(v.host,v.work,self.basis,replace(v.policy,prior=(0,5)))
            with self.assertRaises(ValueError):
                changed.recover(released.pack())
            with self.assertRaises(ValueError):
                v.recover(current.pack())
            self.assertFalse(file.exists())
            for _ in range(2):
                self.assertEqual(v.recover(released.pack()),released)
            self.assertFalse(v.policy.hold(v.read()))

    def test_long_history_and_process_restart(self):
        result = study.storage(self.parent,self.case,self.panel.policy)
        live = result['sessions']
        self.assertEqual([x[0] for x in live],[0,127,128,128])
        self.assertEqual(live[-1],live[-2])
        self.assertEqual(live[0][2:],live[-1][2:])
        self.assertEqual(live[1][2:],[None,'new-evidence'])
        self.assertEqual(result['sizes'][-1][-1]-result['sizes'][-2][-1],result['orphan'])
