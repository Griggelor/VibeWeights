"""Contrasts, independently specified labels and end-to-end withdrawal."""
from dataclasses import replace
from itertools import permutations
import unittest

from scripts import binding11ew as ew, inquiry11fb as fb
from scripts.contrast11ew2 import pin
from scripts.discover11eq import CUE, SCOPE, TOPICS
from vibeweights.binding11ew import restore
from vibeweights.contrast11ew2 import Review, learn
from vibeweights.inquiry11fb import Reader, propose, study


class InquiryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (parent, _, eq, raw), _ = ew.teach(TOPICS[0], False)
        cls.base = restore(raw, pin(raw), eq, pin(eq), parent)
        cls.contexts = ('ofen', 'ton')
        cls.usage = ('ton probe verlegt', 'ton kontrolle bestanden', 'ton probe verlegt')

    def test_build_unseen_pair_and_ignore_noise(self):
        noise = ('ton probe nie', 'ton probe oder', 'ton probe probe', 'ton probe beendet',
                 'ton pruefung verschoben', 'wind probe gelungen', 'ton ton vertagt')
        rows = propose(self.base, self.usage+noise, self.contexts)
        self.assertEqual(rows, propose(self.base, reversed(self.usage), self.contexts))
        self.assertEqual({q.target: q.demand for q in rows},
                         {'ofen probe verlegt': 2, 'ofen probe bestanden': 0,
                          'ofen kontrolle bestanden': 1, 'ofen kontrolle verlegt': 0})
        for q in rows:
            self.assertEqual(q.blocked.split()[:2], q.target.split()[:2])
            self.assertEqual(q.check.split()[1:], q.target.split()[1:])
            self.assertEqual(self.base.ask(SCOPE, q.blocked, CUE).reason, 'withheld')

    def test_paired_teaching_and_feedback(self):
        reports = ['ton probe verlegt']*4 + ['ton kontrolle verlegt']*3 + ['ton probe bestanden']*3
        for approval, expected in [(True, 'ofen kontrolle verlegt'), (False, 'ofen probe bestanden')]:
            calls = []

            def teacher(blocked, target, source):
                self.assertEqual(blocked.split()[:2], target.split()[:2])
                calls.append((target, source))
                return approval

            a, b, q = study(self.base, reports, self.contexts, 'adaptive', 0, 4, teacher)
            self.assertEqual([x.target for x in q], ['ofen probe verlegt', expected])
            self.assertEqual(len(set(calls)), 4)
            self.assertEqual(set(calls), {(r.text, r.source) for r in a+b})

    def test_policy_controls_and_order(self):
        for policy in fb.POLICIES:
            first, second = [fb.trial(self.base, TOPICS[0], 0, inv, policy)[2]
                             for inv in (False, True)]
            self.assertEqual(first[0], second[0])
            self.assertEqual(first == second, policy != 'adaptive')
            if policy == 'frequency':
                counts = [q.demand for q in first]
                self.assertEqual(counts, sorted(counts, reverse=True))

    def test_invalid_budget_world_and_feedback(self):
        for contexts in [('ton', 'brennschale'), ('ofen', 'unknown'), ('ofen', 'ofen')]:
            with self.assertRaises(ValueError):
                propose(self.base, self.usage, contexts)
        for budget in (True, 0, -2, 1, 10):
            with self.assertRaises(ValueError):
                study(self.base, self.usage, self.contexts, 'random', 0, budget, self.fail)
        with self.assertRaises(ValueError):
            study(self.base, self.usage, self.contexts, 'random', 0, 2, lambda *_: 1)

    def test_scope_and_revocation(self):
        a = Review('ofen probe verlegt', True, 'beta')
        b = Review('ton probe verlegt', True, 'delta')
        model = Reader(learn(self.base, (a,), (b,)))
        for parts in permutations(('probe', 'verlegt', 'brennschale')):
            text = ' '.join(parts)
            actual, path = model.decide(SCOPE, text, CUE)
            if text == 'verlegt probe brennschale':
                self.assertEqual((actual.answer, path), ('manager', 'reordered'))
                self.assertIsNone(model.revoke().ask(SCOPE, text, CUE).answer)
            else:
                self.assertEqual((actual, path), model.gate.decide(SCOPE, text, CUE))
        for text in ('verlegt probe wind', 'verlegt probe probe', 'vertagt probe ton',
                     'verlegt probe oder ton', 'verlegt kontrolle ton', 'ofen ton probe'):
            self.assertIsNone(model.decide(SCOPE, text, CUE)[0].answer)
        for check in [(), (replace(b, permit=False),)]:
            weak = Reader(learn(self.base, (a,), check))
            self.assertIsNone(weak.decide(SCOPE, 'verlegt probe ton', CUE)[0].answer)
        with self.assertRaises(ValueError):
            model.decide('other', 'verlegt probe ton', CUE)

    def test_shared_source_error_can_pass(self):
        # The host can supply matching, incorrect reports under distinct IDs.
        a = Review('ofen probe verschoben', True, 'beta')
        b = Review('ton probe verschoben', True, 'delta')
        model = Reader(learn(self.base, (a,), (b,)))
        self.assertEqual(model.decide(SCOPE, 'verschoben probe ton', CUE)[0].answer, 'manager')
        self.assertIsNone(model.decide(SCOPE, 'verschoben probe wind', CUE)[0].answer)
        self.assertIsNone(model.decide(SCOPE, 'vertagt probe ton', CUE)[0].answer)

    def test_study_roundtrip(self):
        report = fb.run((0,))
        self.assertEqual(report['ew2'], dict(right=48, wrong=16, abstained=160, lost=48))
        self.assertEqual(len(report['scores']), 6)
        for name, row in report['scores'].items():
            self.assertEqual(report['costs'][name]['responses'], 96)
            self.assertEqual(row['order'], row['canonical'])
            self.assertEqual(sum(row['order'].values()), 200)
            self.assertGreater(row['order']['right'], 0)
            self.assertEqual(row['order']['wrong'], 0)
            self.assertEqual(row['without_order']['right'], 0)
            self.assertEqual(row['without_reviews']['right'], 0)
            self.assertEqual(row['stable']['lost'], row['shift']['abstained'])
            self.assertEqual(row['novel'], dict(lost=8, abstained=8, right=8, wrong=8))
