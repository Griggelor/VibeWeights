"""Paired effects, provenance, isolation, withdrawal, and the two live deployments."""
from unittest import TestCase
from unittest.mock import patch

import numpy as np
from scripts import peers11kx as p
from vibeweights.peers11kx import Panel, best


class Reports(TestCase):
    def setUp(self):
        self.panel = Panel(lessons=2, questions=8)
        self.bank = 32768*np.eye(4,2048,dtype='i8')
        self.effects = np.zeros((2,8,2),dtype='i8')
        self.age = self.effects.astype(float)
        self.effects[:,2] = [[3,1],[5,1]]
        self.age[:,2] = [1,1]

    def close(self, *tags, tick=1, **kw):
        args = dict(effects=self.effects, age=self.age)
        return self.panel.close(self.bank,tick=tick,origins=frozenset(tags), **(args | kw))

    def view(self, name='target', before=10, bank=None):
        return self.panel.advice(self.bank if bank is None else bank,
                                 before=before, origins=frozenset([name]))

    def test_exact_revision_and_snapshot(self):
        self.assertTrue(self.close('a'))
        self.assertFalse(self.close('a'))
        self.effects[:] = 0
        self.age[:] = 0
        self.assertEqual(self.view(bank=self.bank[::-1]).count,1)
        self.assertEqual(self.view(bank=-self.bank).count,0)
        self.assertEqual(self.view().adjust(self.age[0])[2].tolist(),[1.5,0])
        self.assertEqual(self.view().direct(self.age[0])[2].tolist(),[4.,1.])
        with self.assertRaises(ValueError):
            self.close('a')

    def test_copy_through_teacher_including_self(self):
        self.close('schoolA','teacher')
        self.close('schoolB','other')
        self.assertEqual(self.view().count,2)
        self.close('other','teacher',tick=3)
        self.assertEqual(self.view(before=3).count,2)
        self.assertEqual(self.view().count,1)
        self.assertEqual(self.view('schoolA').count,0)
        self.assertEqual(self.view('other').count,0)
        self.assertEqual(self.view(before=1).count,0)

    def test_earliest_report_deterministic_with_shared_input(self):
        for rev in (True,False):
            self.panel = Panel(lessons=2,questions=8)
            for tag in sorted('ab', reverse=rev):
                self.close(tag,'shared',effects=self.effects if tag=='a' else self.effects*0)
            self.assertEqual(self.view().direct(self.age[0])[2].tolist(),[4.,1.])

    def test_temporal_and_schema_guards(self):
        for kw in (dict(effects=self.effects[:1]),dict(effects=-self.effects),
                   dict(effects=self.effects.astype(float)),dict(age=self.age*np.nan),
                   dict(age=self.age[:1]),dict(tick=True),dict(tick=0)):
            with self.assertRaises(ValueError):
                self.close('a', **kw)
        self.effects[0,4,1] = 7
        with self.assertRaises(ValueError):
            self.close('a')
        for tag in ('',None,' a'):
            with self.assertRaises(ValueError):
                self.close(tag)
        self.assertEqual(self.view().count,0)

    def test_price_and_ties(self):
        self.close('a')
        v = self.view().direct(self.age[0])
        self.assertEqual(best(v,1),2)
        self.assertEqual(best(v,4),0)
        for loss in (False,0,1.0,2**54):
            with self.assertRaises(ValueError):
                best(v,loss)


class Laboratory(TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(907)
        cls.stream = rng.integers(0,100,(4,8,10,2048),dtype='i2')
        cls.banks = p.offers(*rng.integers(0,100,(2,8,8,2048),dtype='i2'), 'lesson')
        cls.model = p.kl.kd.load(p.kl.kd.ARCHIVE/'kd_fit.json')
        cls.frozen = p.ks.policies(p.HISTORY.read_bytes())

    def test_family_and_history(self):
        rows, hist = p.family(0,self.banks,self.stream,self.frozen,self.model)
        self.assertEqual([r['peers'] for r in rows],np.repeat(range(4),12).tolist())
        self.assertEqual(len(hist),16)
        for r in rows[:12]:
            for offset in (0,14):
                a,b,c,d,e,f = r['picks'][offset:offset+6]
                self.assertEqual((a,b,c,d),(e,f,e,f))
        for j,h in enumerate(hist):
            for i,counts in enumerate(h['counts']):
                for z in range(2):
                    event = sum(r['effects'][r['picks'][i]][z] for r in rows[j*3:j*3+3])
                    self.assertEqual(event,sum(n*counts[3*z+n-1] for n in (1,2,3)))

    def test_dependency_and_duplicate(self):
        for banks, streams in ((self.banks, self.stream[[0,0,2,3]]),
                               (self.banks[:2]+[self.banks[1][::-1]], self.stream)):
            with self.assertRaises(ValueError):
                p.family(0,banks,streams,self.frozen,self.model)

    def test_changed_second_price_deployment_is_detected(self):
        compile_one = p.kr.compile_one
        calls = []
        def change(*args):
            calls.append(1)
            out = compile_one(*args)
            return -out if len(calls)==2 else out
        with patch.object(p.kr,'compile_one',side_effect=change):
            with self.assertRaisesRegex(ArithmeticError,'deployment'):
                p.family(0,self.banks,self.stream,self.frozen,self.model)

    def test_overlap_can_distinguish_identical_margins(self):
        one = np.tile([True,False,True,False], (28,1))
        own = np.array([False,False,True,True])
        self.assertEqual(p.overlap([one,one,one],own)[0],[0,0,1,0,0,1])
        self.assertEqual(p.overlap([one,one,~one],own)[0],[1,1,0,1,1,0])

    def test_exact_ties_cannot_diverge_between_recipient_schools(self):
        x = np.zeros_like(self.stream)
        for s,j,t in np.ndindex(4,8,10):
            x[s,j,t,100+80*s+j*10+t] = 1024 if t<2 else 200
            if t>=2:
                x[s,j,t,j] = 1004
        bank = 32768*np.eye(8,2048,dtype='i8')
        def run(rows):
            return p.family(0,[rows,*self.banks[1:]],x,self.frozen,self.model)
        a,b = run(bank),run(bank[::-1])
        self.assertEqual(a[0][12]['picks'],b[0][12]['picks'])
        self.assertEqual(a,b)

    def test_repeated_future_question_is_blocked_before_fitting(self):
        x = self.stream.copy()
        x[1,:,2:] = x[0,:,2:]
        with self.assertRaisesRegex(ValueError,'repeated local case'):
            p.family(0,self.banks,x,self.frozen,self.model)
