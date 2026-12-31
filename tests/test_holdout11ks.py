"""Verify the frozen choice, isolation and actual deployment on a miniature KS school."""
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import numpy as np
from scripts import holdout11ks as ks

KR = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/lease11kk/kr.json'


class Holdout(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = KR.read_bytes()
        cls.frozen = ks.policies(cls.raw)
        cls.model = ks.kl.kd.load(ks.kl.kd.ARCHIVE/'kd_fit.json')
        cls.native = np.random.default_rng(745).integers(0,100,(8,36,2048),dtype='i2')
        cls.other = np.random.default_rng(469).integers(0,100,(8,10,2048),dtype='i2')

    def test_artifact_binding(self):
        for changed in (self.raw[:-1],self.raw+b' ',self.raw.replace(b'"published":0',b'"published":1')):
            with self.assertRaises(ValueError):
                ks.policies(changed)

    def test_no_refit_no_future(self):
        before = self.native.copy()
        changed = before.copy()
        changed[:,12:] = 5
        with patch.object(ks.kr,'fit',side_effect=AssertionError):
            a = next(ks.school(28300,before,self.other,self.model,self.frozen))
            b = next(ks.school(28300,changed,self.other,self.model,self.frozen))
        for key in ('x','picks','heads'):
            self.assertEqual(a[key],b[key])
        self.assertEqual(len(a['heads']),8)
        self.assertEqual(len(a['picks']),6)
        np.testing.assert_array_equal(before,self.native)

    def test_detect_changed_live_path_even_at_equal_accuracy(self):
        compile_one = ks.kr.compile_one
        calls = []
        def substitute(*args):
            head = compile_one(*args)
            calls.append(1)
            return head*2 if len(calls)==1 else head
        with patch.object(ks.kr,'compile_one',side_effect=substitute):
            with self.assertRaisesRegex(ArithmeticError,'selected path'):
                next(ks.school(28301,self.native,self.other,self.model,self.frozen))

    def test_unrelated_version_does_not_change_fully_matching_arm(self):
        def initial(foreign):
            return next(ks.school(28314,self.native,foreign,self.model,self.frozen))
        self.assertEqual(initial(self.other),initial(self.other[::-1]))

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            next(ks.school(28301,self.native[:,:35],self.other,self.model,self.frozen))
