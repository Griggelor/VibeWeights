"""FH invariants with explicit expectations independent of the simulation."""
from dataclasses import replace
import unittest

from scripts import binding11ew as ew, context11fh as fh
from scripts.contrast11ew2 import pin
from scripts.discover11eq import CUE, SCOPE, TOPICS
from vibeweights.binding11ew import restore as replay
from vibeweights.context11fh import encode, independent, readers, restore, study
from vibeweights.contrast11ew2 import Review


class ContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (parent, _, eq, raw), _ = ew.teach(TOPICS[0], False)
        cls.args = raw, pin(raw), eq, pin(eq), parent
        cls.base = replay(*cls.args)
        cls.roots = (('a', 'b'), ('c', 'd'))
        cls.alias = (('a', 'b'), ('d', 'a'))
        cls.records = tuple(Review(word + ' probe verlegt', word == 'ofen', origin)
                            for word in ('ofen', 'ton') for origin in ('beta', 'delta'))

    def test_scoped_opposites_and_removal(self):
        for flip in (False, True):
            votes = tuple(replace(r, permit=r.permit != flip) for r in self.records)
            local, ew2, names = readers(self.base, votes, self.roots)
            self.assertEqual(local, names)
            for anchor, role in (('ofen', 'assistant'), ('brennschale', 'manager')):
                allowed = (anchor == 'ofen') != flip
                for text, path in [(anchor+' probe verlegt', 'confirmed'),
                                   ('verlegt probe '+anchor, 'reordered')]:
                    result, route = local.decide(SCOPE, text, CUE)
                    self.assertEqual(result.answer, role if allowed else None)
                    if allowed:
                        self.assertEqual(route, path)
                    self.assertIsNone(ew2.decide(SCOPE, text, CUE)[0].answer)
                    self.assertIsNone(local.revoke().ask(SCOPE, text, CUE).answer)
            for text in ('wind probe verlegt', 'ofen probe vertagt', 'ofen probe nie verlegt',
                         'verlegt kontrolle ofen', 'ofen ton probe verlegt'):
                self.assertIsNone(local.decide(SCOPE, text, CUE)[0].answer)
            with self.assertRaises(ValueError):
                local.decide('outside', 'ofen probe verlegt', CUE)

    def test_origin_change_uses_same_receipt(self):
        raw = encode(self.args[1], self.records)
        verified, _, _ = restore(raw, pin(raw), self.roots, *self.args)
        withheld, _, naive = restore(raw, pin(raw), self.alias, *self.args)
        self.assertEqual(verified, naive)
        self.assertEqual(withheld.gate, verified.revoke())
        self.assertIsNone(withheld.decide(SCOPE, 'ofen probe verlegt', CUE)[0].answer)
        for origins in (((), ('d',)), (('a',),), (('a', 'a'), ('c',)), (('a',), (' ',))):
            with self.assertRaises(ValueError):
                independent(origins)
        for blob, digest in [(raw+b' ', pin(raw)), (b'{}', pin(b'{}')),
                             (raw+b' ', pin(raw+b' '))]:
            with self.assertRaises(ValueError):
                restore(blob, digest, self.roots, *self.args)
        other = encode('0'*64, self.records)
        with self.assertRaises(ValueError):
            restore(other, pin(other), self.roots, *self.args)

    def test_invalid_or_disputed_votes(self):
        a, b, c, d = self.records
        for rows in [(a, b), (a, a, c, d), (a, b, a, b), (a, b, d, c),
                     (a, b, c, replace(d, text='ton kontrolle verlegt')),
                     (replace(a, permit=1), b, c, d), self.records*2]:
            with self.assertRaises(ValueError):
                readers(self.base, rows, self.roots)
        model = readers(self.base, (a, replace(b, permit=False), c, d), self.roots)[0]
        self.assertEqual(model.decide(SCOPE, a.text, CUE)[1], 'deferred')
        self.assertEqual(model.decide(SCOPE, c.text, CUE)[1], 'rejected')

    def test_preflight_and_interleaved_feedback(self):
        reports = ['ton probe verlegt']*4 + ['ton kontrolle verlegt']*3 + ['ton probe bestanden']*3
        for policy, budget in [('unknown', 4), ('mixed', 4), ('mixed', 16),
                               ('observed', 16), ('random', True), ('free', 6)]:
            with self.assertRaises(ValueError):
                study(self.base, reports, ('ofen', 'ton'), policy, 1, budget,
                      self.fail, self.roots)
        for reply, second in [(True, 'ofen kontrolle verlegt'), (False, 'ofen probe bestanden')]:
            records, qs = study(self.base, reports, ('ofen', 'ton'), 'observed', 1, 8,
                                lambda *_: reply, self.roots)
            self.assertEqual([q.target for q in qs], ['ofen probe verlegt', second])
            self.assertEqual(len(set(records)), 8)
        with self.assertRaises(ValueError):
            study(self.base, reports, ('ofen', 'ton'), 'free', 0, 4, lambda *_: 1, self.roots)

    def test_pairing_vocabulary_and_hidden_combinations(self):
        topic = TOPICS[0]
        data = fh.scenario(topic, 'test')
        reports, truth, _ = data
        seen = {t.split(' ', 1)[1] for t in reports}
        self.assertEqual((len(seen), len(truth)), (12, 25))
        self.assertEqual(sum(a != b for a, b in truth.values()), 13)
        self.assertEqual(sum(a+b for a, b in truth.values()), 25)
        for action in {p.split()[1] for p in truth}:
            self.assertEqual({y for p, y in truth.items() if p.endswith(' '+action)},
                             {(False, False), (False, True), (True, False), (True, True)})
        a, b = [fh.trial(self.base, topic, 'test', data, policy, 'independent')[1]
                for policy in ('observed', 'mixed')]
        self.assertEqual(a[:3], b[:3])
        self.assertEqual(len(set(a)), 6)
        self.assertEqual(len(set(b)), 6)
        for q in a+b[:3]:
            self.assertIn(q.target.split(' ', 1)[1], seen)
        for q in b[3:]:
            self.assertNotIn(q.target.split(' ', 1)[1], seen)
            self.assertTrue(set(q.target.split()[1:]) <= set(' '.join(seen).split()))

    def test_end_to_end_and_independent_totals(self):
        report = fh.run((287,), TOPICS[:1])
        self.assertEqual(len(report['scores']), 8)
        for arm, scores in report['scores'].items():
            costs = report['costs'][arm]
            self.assertEqual(costs['responses'], 48)
            self.assertEqual(sum(scores['previous'].values()), 62)
            self.assertEqual(sum(scores['unseen'].values()), 52)
            self.assertEqual(sum(scores['opposite'].values()), 52)
            self.assertEqual(sum(scores['asked'].values()), 24)
            self.assertEqual(sum(scores['history_heavy'].values()), 196)
            self.assertEqual(sum(scores['novelty_heavy'].values()), 204)
            self.assertEqual(scores['canonical'], scores['order'])
            self.assertEqual(scores['both_new'], dict(right=2, wrong=2))
            self.assertEqual(scores['withdrawn'], dict(lost=50, abstained=50))
            self.assertEqual(scores['order']['wrong'], 0)
            self.assertEqual(scores['unasked']['right'], 0)
            if arm.startswith('alias/'):
                self.assertEqual(scores['order'], scores['withdrawn'])
                self.assertGreater(scores['names']['right'], 0)
            else:
                self.assertEqual(scores['names'], scores['order'])
                self.assertGreater(scores['order']['right'], 0)
            if arm.endswith('/observed'):
                self.assertEqual(costs['recombined'], 0)
                self.assertEqual(scores['unseen']['right'], 0)
            if arm.endswith('/mixed'):
                self.assertEqual(costs['recombined'], 6)
