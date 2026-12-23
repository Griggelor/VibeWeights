import json
from pathlib import Path
import sys
import unittest
try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest('optional NumPy')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from apply11as import Application
from guest11as import ABC, prompt, visible
from life11as import (Agency, Head, assess, grade, labels, play, probabilities, target, teach)
from vibeweights.dream11as import Pool, reverse, twostep


class ExperienceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guest = {(i, j): (int(target(i, False)[j])+1) % 4 for i in range(8) for j in range(8)}
        cls.course = play(31, cls.guest)

    def test_guest_visibility(self):
        for (i, j) in self.guest:
            self.assertNotIn(ABC[j % 4]+'->', prompt(i, j))
            self.assertEqual(prompt(i, j).count('->'), visible(i, j))

    def test_restart_and_availability(self):
        self.assertEqual(self.course, play(31, self.guest, resume=False))
        self.assertEqual(len(self.course['trace']), 48*24)
        for t in self.course['trace']:
            if t['mode'] == 'guest':
                self.assertLess(t['i'], 8)
                self.assertLess(t['t'], 12)
                self.assertFalse(t['accepted'])
            if t['mode'] in ('check', 'experiment'):
                self.assertIn(t['row'] % 4, t['access'])

    def test_no_denied_answer_in_head(self):
        for i in range(8):
            variants = self.course['forks'][i]
            self.assertEqual(variants['guest'][0], variants['nothing'][0])
            self.assertEqual(variants['direct'][1][1], variants['guest'][1][1])
        for i, log in self.course['ledger'].items():
            self.assertEqual(teach(log).save(), self.course['library'][i])
        self.assertGreater(assess(self.course)['rejected'], 0)

    def test_independent_composition(self):
        models = [teach(enumerate(target(i, True))).save() for i in range(8)]
        np.testing.assert_array_equal(grade(models, range(8), True), [[224, 0, 0]]*8)
        np.testing.assert_array_equal(probabilities(models).argmax(-1), labels(range(8), True))
        np.testing.assert_array_equal(grade([Head().save()], [0], True), [[0, 0, 224]])

    def test_reversal_and_retraction(self):
        log = [(4, 3), (0, 2), (4, 1)]
        self.assertEqual(teach(log).w[4].argmax(), 1)
        self.assertEqual(teach(log, 2).w[4].argmax(), 3)
        self.assertEqual(teach(log, 2).save(), teach(log[:2]).save())
        self.assertRaises(ValueError, Application, dict(methods=[], heads=[], history=log))

    def test_state_growth_and_detached_copy(self):
        net = Pool(5)
        net.expand(2)
        frozen = net.save()
        clone = Pool.load(json.loads(json.dumps(frozen)))
        clone.expand(3)
        np.testing.assert_array_equal(net.weights(), clone.weights()[:2])
        source = teach(enumerate(target(0, False))).probabilities().reshape(1, 2, 4, 4)
        self.assertEqual(clone.practice(0, source, 2, 'dream'), 16)
        self.assertEqual(net.save(), frozen)
        self.assertFalse(np.array_equal(net.weights(), clone.weights()[:2]))

    def test_two_step_gradient(self):
        rng = np.random.default_rng(116)
        p = rng.random((2, 2, 4, 4))
        u = rng.normal(size=p.shape)
        g = rng.normal(size=twostep(p).shape)
        epsilon = 1.e-6
        numeric = ((twostep(p+epsilon*u)-twostep(p-epsilon*u))*g).sum()/(2*epsilon)
        self.assertAlmostEqual(float(numeric), float((reverse(p, g)*u).sum()), places=6)

    def test_conflict_uses_earlier_evidence_and_age(self):
        from revisit11as import plan
        clean = teach(enumerate(target(1, False)))
        duplicate = Head(clean.save())
        duplicate.observe(2, int(clean.w[0].argmax()))
        later = dict(library={49: duplicate.save()}, ledger={49: [(2, 1), (0, 1)]})
        self.assertEqual(plan({0: clean.save()}, later), [[49, [0, 2], 2, 1]])
        self.assertFalse(plan({0: duplicate.save()}, later))

    def test_quotas_in_live_routing(self):
        from movie11as import policies
        from vibeweights.budget11as import Gate
        rng = np.random.default_rng(413)
        feat, last, deep = rng.random((65, 11)), rng.random((65, 32)), rng.random((65, 32))
        gate = Gate(11).fit(feat, last, deep, last)
        calibration = np.quantile(feat[:, 0], np.linspace(0, 1, 101))
        _, masks, _ = policies(gate, feat, last, calibration)
        self.assertEqual([int(v.sum()) for v in masks], [16, 16, 16])
        feat[42:] = 10
        last[42:] = 20
        _, alternative, _ = policies(gate, feat, last, calibration)
        for actual, changed in zip(masks, alternative):
            np.testing.assert_array_equal(actual[:42], changed[:42])
