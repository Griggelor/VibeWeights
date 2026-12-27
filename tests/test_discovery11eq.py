from dataclasses import replace
import unittest

from vibeweights.discovery11eq import Experience, confirm, propose
from vibeweights.demand11eo import Workshop
from vibeweights.inquiry11ek import Inquiry
from vibeweights.world11eh import School


def row(text, term='doctor', source='a'):
    return Experience(text, 'spark', term, source)


class Discovery(unittest.TestCase):
    def setUp(self):
        reader = Inquiry([('hill sky', 'land'), ('hill high', 'land'),
                          ('sea wave', 'bay'), ('sea deep', 'bay')], (), confirm=True)
        start = Workshop.empty(School('quiz', reader.router, ('artist', 'doctor'),
                                      ('spark',), ('a', 'b', 'c')))
        self.base = start.revise(start.pin, 'quiz', 'land', 'a', 'spark', 1, 'artist')
        self.rows = [row('hill pine tree'), row('pine leaf', source='b'),
                     row('hold still', None)]
        self.checks = [row('pine wood', source='c'), row('hill path', 'artist', 'c')]

    def branch(self, rows=None, checks=None):
        p = propose(self.base, 'quiz', self.rows if rows is None else rows)
        return confirm(p, 'quiz', self.checks if checks is None else checks)

    def test_blind_spot_transfer_and_removal(self):
        self.assertEqual(self.base.survey('quiz', [(r.text, r.cue) for r in self.rows[:2]]),
                         ((), {'unknown': 1}))
        p = propose(self.base, 'quiz', self.rows)
        self.assertEqual((p.missed, p.open_count, p.anchors), (1, 1, ('pine',)))
        before = self.base.council.pack()
        b = self.branch()
        self.assertEqual(b.status, 'accepted')
        self.assertEqual(b.ask('quiz', 'red pine', 'spark').answer, 'doctor')
        self.assertEqual(b.ask('quiz', 'hill red', 'spark').answer, 'artist')
        self.assertEqual(b.ask('quiz', 'hill pine', 'spark').reason, 'conflict')
        self.assertEqual(b.ask('quiz', 'pine still hold red', 'spark').reason, 'withheld')
        self.assertEqual(b.ask('quiz', 'kein pine', 'spark').reason, 'operator')
        self.assertEqual(before, b.rollback().council.pack())
        self.assertIsNone(b.rollback().council.ask('quiz', 'red pine', 'spark',
                                                   'doctor', 'artist').answer)
        self.assertEqual(b.active.pin, self.branch(self.rows[::-1], self.checks[::-1]).active.pin)

    def test_no_support_no_activation(self):
        self.assertEqual(self.branch([]).status, 'insufficient')
        self.assertEqual(self.branch([self.rows[0], row('pine tree leaf')]).status, 'insufficient')
        self.assertEqual(self.branch([self.rows[0], row('pine leaf', 'artist', 'b')]).status,
                         'disagreement')
        self.assertEqual(self.branch(self.rows + [row('hill pine', 'artist')]).status, 'no_anchor')
        for checks in ([], self.checks[:1], self.checks[1:]):
            self.assertEqual(self.branch(checks=checks).status, 'unverified')
        for extra, reason in [(row('red pine', 'artist', 'c'), 'false_claim'),
                              (row('hill pine red', 'artist', 'c'), 'lost_hit'),
                              (row('red pine', None, 'c'), 'false_claim')]:
            b = self.branch(checks=self.checks+[extra])
            self.assertEqual(b.status, reason)
            self.assertIs(b.active, self.base)

    def test_guardrails(self):
        for r in (row('pine hill tree', source='c'), row('pine tree new'),
                  row('nie pine', source='c'), row('pine', 'other', 'c'),
                  row('pine', source='z'), replace(self.checks[0], focus='wood')):
            with self.assertRaises(ValueError):
                self.branch(checks=[r])
        p = propose(self.base, 'quiz', self.rows)
        with self.assertRaises(ValueError):
            confirm(replace(p, anchors=('leaf',)), 'quiz', self.checks)
        with self.assertRaises(ValueError):
            self.branch().ask('other', 'hold still', 'spark')
        with self.assertRaises(ValueError):
            self.branch([replace(self.rows[0], focus='absent')])

    def test_panel(self):
        from scripts.discover11eq import run
        summary = run()['summary']
        for arm, expected in [('baseline', (0, 8, 24)), ('sentence', (0, 8, 24)),
                              ('short', (16, 0, 16)), ('long', (16, 0, 16)),
                              ('counter', (24, 0, 8))]:
            s = summary[arm]['scores']
            self.assertEqual(tuple(s['new'][k] for k in ('right', 'wrong', 'missing')), expected)
            self.assertEqual(s['retained']['right'], 16)
            self.assertEqual(s['unknown']['abstained'], 24)
            if arm in ('counter', 'short', 'long'):
                self.assertEqual(s['denied']['abstained'], 24)
            # Known failure, report independently of exact and expanded denials.
            self.assertEqual(s['substitution']['wrong'], 8)
