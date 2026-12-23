import json
from pathlib import Path
import tempfile
import unittest
import numpy as np
from campus11au import Bank, Course, TOPICS, SEEDS
from material11au import activity_features
from sleep11au import retention
from subjects11au import Arithmetic, cases
from transfer11au import transfer
from vibeweights.campus11au import Agenda, Learner, basis, read, write, seal


def fixture(path,shared=False):
    rng=np.random.default_rng(451)
    data={}
    for topic in ('actions','words0','change'):
        for index,split in enumerate(('train','test')):
            x=rng.integers(0,20,size=(256,12))
            x[:,-2:]=-1
            y=rng.integers(0,64 if topic.startswith('words') else 2,size=len(x))
            group=np.full(len(x),0 if shared else index)
            for k,v in zip('xyg',(x,y,group)):
                data[f'{topic}_{split}_{k}']=v
    np.savez(path,**data)
    return Bank(path)


class Education(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root=Path(folder.name)
        self.bank=fixture(self.root/'input.npz')

    def test_resume_across_next_lessons(self):
        c=Course(SEEDS[0],'free',self.bank)
        for _ in range(90):
            c.step()
        path=self.root/'s.npz'
        token=write(path,*c.export())
        b=Course.resume(self.bank,path,token)
        for _ in range(48):
            c.step()
            b.step()
        self.assertEqual(seal(*b.export()),seal(*c.export()))
        self.assertEqual(c.history.stats,b.history.stats)
        self.assertTrue(c.history.risk.xy.any())

    def test_exam_has_no_effect(self):
        a,b=[Course(SEEDS[0],'cycle',self.bank) for _ in range(2)]
        for _ in range(16):
            a.step()
            b.step()
        self.assertEqual(a.exam(),json.loads(json.dumps(a.exam())))
        for _ in range(20):
            a.step()
            b.step()
        self.assertEqual(seal(*a.export()),seal(*b.export()))

    def test_no_hidden_grades(self):
        c=Course(SEEDS[1],'free',self.bank)
        d=Course(SEEDS[1],'free',fixture(self.root/'b.npz'))
        for x,y in d.bank.test.values():
            x.fill(0)
            y.fill(0)
        for _ in range(48):
            c.step()
            d.step()
        self.assertEqual(seal(*c.export()),seal(*d.export()))

    def test_reject_cross_split(self):
        with self.assertRaises(ValueError):
            fixture(self.root/'leak.npz',True)

    def test_reject_mismatch_and_overwrite(self):
        m=Course(SEEDS[2],'free',self.bank)
        p=self.root/'check.npz'
        t=write(p,*m.export())
        with self.assertRaises(ValueError):
            read(p,'wrong')
        with self.assertRaises(FileExistsError):
            write(p,*m.export())
        self.bank.key='different'
        with self.assertRaises(ValueError):
            Course.resume(self.bank,p,t)

    def test_actual_budget(self):
        c=Course(SEEDS[0],'cycle',self.bank)
        for _ in range(80):
            c.step()
        n=sum(m.n for m in c.math.models.values())+sum(int(a.sum()) for a in c.count.values())
        self.assertEqual(n+c.plan.stats['return'][0]*64,80*64)
        self.assertGreater(sum(c.revisits.values()),0)

    def test_earlier_heads(self):
        c=Course(SEEDS[2],'free',self.bank)
        old=c.parent['stream']['duplicates']['state']['memory']
        self.assertEqual(old[0]['head'],c.history.live[0].head.save())
        previous=len(old[0]['log'])
        c.history.learn(c.seed,0)
        self.assertEqual(previous,len(old[0]['log']))
        self.assertEqual(previous+16,len(c.history.live[0].experiences))

    def test_rehearsal_isolated(self):
        c=Course(SEEDS[3],'cycle',self.bank)
        for _ in range(28):
            c.step()
        s=seal(*c.export())
        data=retention(c,'actions')
        self.assertEqual(seal(*c.export()),s)
        self.assertEqual(sum(data['sizes']),256)

    def test_padding_is_not_a_token(self):
        v=Bank.encode('words0',np.array([[2,2,14]+[-1]*9]))
        self.assertEqual(v.shape,(1,768))
        self.assertEqual(v.sum(),3)
        self.assertEqual(v[0,2],2)

    def test_no_duration_leak(self):
        f=np.random.default_rng(802).integers(256,size=(91,48,64)).astype(np.uint8)
        a=activity_features(f)
        f[33:]=0
        b=activity_features(f)
        np.testing.assert_array_equal(a[0],b[0])
        self.assertFalse(np.array_equal(a[-1],b[-1]))

    def test_extend_policy(self):
        a=Agenda(['a'],135)
        a.observe('a',.6)
        a.add('more')
        b=Agenda.load(json.loads(json.dumps(a.state())))
        self.assertEqual([a.choose() for _ in range(40)],[b.choose() for _ in range(40)])
        with self.assertRaises(ValueError):
            b.observe('more',np.nan)

    def test_numerical_learning(self):
        a=Arithmetic()
        rng=np.random.default_rng(714)
        for _ in range(5):
            x,y=cases('oberstufe',0,rng,64)
            a.teach('independent','Steigung',x,y)
        xt,yt=cases('oberstufe',0,rng,256,True)
        np.testing.assert_allclose(a.predict('independent',xt),yt,rtol=1.e-6,atol=1.e-5)
        self.assertIsNone(a.route('unbekannt'))
        self.assertEqual(0,sum(transfer(a,755).values()))

    def test_ambiguity(self):
        a=Arithmetic()
        a.cues={'a':['Tie Break'],'b':['Tie Break']}
        self.assertIsNone(a.route('Tie Break'))

    def test_teacher_examples(self):
        samples={'oberstufe':[23,40,23,0.06],'mathematik':[-2,7,29,22],
                 'volkswirtschaft':[-9,23,-65,-2],'informatik':[24,3,24,10]}
        for topic,values in samples.items():
            for task,gold in zip(TOPICS[topic],values):
                self.assertAlmostEqual(task[-1](2,3,4,5),gold)
