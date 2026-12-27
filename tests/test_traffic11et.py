from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import traffic11et as lab, utility11ep as ep
from vibeweights.traffic11et import Traffic


class TrafficStudy(unittest.TestCase):
    def setUp(self):
        self.home = ep.initial()
        self.t = Traffic(self.home, 'periods')

    def test_two_possible_histories_by_hand(self):
        # First bucket counts (2,0,0,0). One event in the second bucket has
        # probability 1/4 on restart and 1/6 on continuation. Posterior 1/7.
        self.t.observe(self.home, ep.SCOPE, 0, ['seminar', 'seminar'])
        self.t.observe(self.home, ep.SCOPE, 1, ['herd'])
        scores = self.t.estimate()
        self.assertAlmostEqual(sum(scores.values()), 1)
        self.assertAlmostEqual(scores['campus'], 1/7/5+6/7*3/7)
        self.assertAlmostEqual(scores['kitchen'], 1/7*2/5+6/7*2/7)
        self.assertEqual(self.t.observe(self.home, ep.SCOPE, 2, ['unknown','herd seminar']), 2)
        self.assertEqual(self.t.estimate(), scores)

    def test_reordering_and_reload_without_text(self):
        visits = ['herd eins', 'anleger zwei', 'anleger drei']
        for method in Traffic.MODES:
            a = Traffic(self.home, method)
            b = Traffic(self.home, method)
            a.observe(self.home, ep.SCOPE, 0, visits)
            b.observe(self.home, ep.SCOPE, 0, reversed(visits))
            raw = a.pack()
            self.assertNotIn(b'anleger', raw)
            self.assertEqual(raw, b.pack())
            restored = Traffic.unpack(raw, ep.pin(raw), self.home)
            self.assertEqual(restored.estimate(), b.estimate())
            with self.assertRaises(ValueError):
                Traffic.unpack(raw, 'a'*64, self.home)
            other = replace(self.home.council.school, scope='other')
            with self.assertRaises(ValueError):
                Traffic.unpack(raw, ep.pin(raw), replace(self.home, council=replace(
                    self.home.council, school=other)))

    def test_invalid_series_no_effect(self):
        before = self.t.pack()
        for contexts in ('herd', ['herd', 'BAD']):
            with self.assertRaises(ValueError):
                self.t.observe(self.home, ep.SCOPE, 0, contexts)
        with self.assertRaises(ValueError):
            self.t.observe(self.home, ep.SCOPE, 1, ['herd'])
        with self.assertRaises(ValueError):
            self.t.observe(self.home, 'other', 0, ['herd'])
        self.assertEqual(self.t.pack(), before)
        self.t.observe(self.home, ep.SCOPE, 0, ['herd'])
        with self.assertRaises(ValueError):
            self.t.observe(self.home, ep.SCOPE, 0, ['herd'])

    def test_no_paid_reviews_or_test_queries_and_identical_start(self):
        stream = ep.stream
        with TemporaryDirectory() as tmp:
            def route(seed, turn, group, channel):
                self.assertEqual(channel, 5)
                return stream(seed, turn, group, channel)

            with patch.object(ep, 'stream', side_effect=route), patch.object(
                    ep, 'follow', side_effect=AssertionError('review leakage')):
                a = lab.series(Path(tmp), 'stable', 80, 'periods')
                b = lab.series(Path(tmp), 'shift', 80, 'periods')
            self.assertEqual(a['models'][0], b['models'][0])
            self.assertNotEqual(a['models'][1:], b['models'][1:])
            self.assertEqual(a['reviews'], {})

    def test_missing_meanings_count_even_when_unanswered(self):
        a = [('seminar', 'novaaa')]*4+[('herd', 'novaaa')]
        offers, _ = self.home.survey(ep.SCOPE, a)
        self.assertEqual(self.t.select(self.home, ep.SCOPE, 0, offers).world, 'campus')
        self.assertIsNone(self.home.council.ask(ep.SCOPE, 'herd', 'novaaa', *ep.TERMS).answer)
        self.t.observe(self.home, ep.SCOPE, 0, ['herd'])
        self.assertEqual(self.t.select(self.home, ep.SCOPE, 1, offers).world, 'kitchen')
        with self.assertRaises(ValueError):
            self.t.select(self.home, ep.SCOPE, 1, (replace(offers[0], snapshot='a'*64),))
