"""Independent audit of staged purchases on a real FA history and held-out FR stream."""
from collections import Counter
from itertools import combinations
import unittest
from unittest.mock import patch

from scripts import demand11fr as fr


class Guard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent, cls.state, _ = fr.fa.history('stable', 496)
        cls.models = fr.fit.load()
        cls.cases, cls.options = fr.fk.inputs(496, 'routine', cls.parent, cls.state)
        cls.pool = cls.cases + tuple(o.case for o in cls.options)
        cls.blocks = tuple(fr.stream(496, 0, 'abrupt')[1])

    def episode(self, blocks, trace):
        return fr.episode(self.models, 496, 'stable', 'routine', self.parent, self.state,
                          blocks, trace=trace)

    def test_paid_cache_cannot_be_forged_or_revised(self):
        c = self.options[0].case
        for first in ('keep', 'check'):
            with self.subTest(first=first):
                calls = []
                branch = fr.Branch(self.parent, (c,), 1, lambda c,a: calls.append(a) or True)
                branch.buy((first,))
                before = branch.model.pack()
                with self.assertRaises((ValueError, TypeError)):
                    branch.replies[c.key] = first == 'keep'
                    branch.buy(('check',))
                self.assertEqual(branch.model.pack(), before)
                self.assertEqual(calls, ['check'] if first == 'check' else [])

    def test_failure_does_not_retry_or_publish_partial_receipts(self):
        pool = tuple(o.case for o in self.options[:3])
        calls = []

        def contact(c, action):
            calls.append(c.key)
            if len(calls) == 3:
                raise TimeoutError
            return False

        branch = fr.Branch(self.parent, pool, 3, contact)
        branch.buy(('check', 'keep', 'keep'))
        snapshot = branch.model.pack()
        with self.assertRaises(TimeoutError):
            branch.buy(('check',)*3)
        with self.assertRaises(ValueError):
            branch.buy(('check',)*3)
        self.assertEqual(branch.model.pack(), snapshot)
        self.assertEqual(branch.replies, {pool[0].key: False})
        self.assertEqual(calls, [c.key for c in pool])

    def test_malformed_or_extended_traffic_is_not_an_episode(self):
        # Both signed counts map to the same topic. Aggregate validation misses them.
        forged = {('campus', 'novatb'): -32, ('campus', 'novadb'): 64}
        for name, stream in [('mapping', (forged,) + self.blocks[1:]),
                             ('short', self.blocks[:-1]), ('extra', self.blocks + (None,))]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.episode(stream, [])

    def test_decisions_are_final_before_retrieving_the_next_period(self):
        trace, at_read = [], []

        def observed():
            for block in self.blocks:
                at_read.append(tuple(trace))
                yield block

        rows, _, release, _ = self.episode(observed(), trace)
        self.assertIn(release, range(1, 12))
        for t, previous in enumerate(at_read):
            self.assertEqual(tuple(row for row in trace if row[0] <= t), previous)
        self.assertEqual([t for t,arm,_ in trace if arm == 'clock'], [0,11])
        self.assertEqual([t for t,arm,_ in trace if arm == 'count'], [0,release])
        changed = []
        # Replace the entire suffix, starting at the first new decision.
        future = ((self.pool[0].key,)*32,) * (20-release)
        alt, _, when, _ = self.episode(self.blocks[:release]+future, changed)
        self.assertEqual(when, release)
        self.assertEqual([x for x in changed if x[0] <= release], list(at_read[release]))
        self.assertNotEqual(alt, rows)

    def test_clock_maximizes_remaining_gain_with_only_the_first_eleven_periods(self):
        trace = []
        self.episode(self.blocks, trace)
        first, final = [a for _,name,a in trace if name == 'clock']
        scores = self.models[-1].offers(self.cases, self.options)
        counts = [n+1 for n in fr.prior(self.state)]
        for block in self.blocks[:11]:
            for key in block:
                counts[fr.topic(key)] += 1
        prices = {'check':1, 'teach':2}
        remaining = 6 - sum(prices.get(a,0) for a in first)
        self.assertEqual(remaining, 2)
        candidates, selected = [], []
        for i,offer in enumerate(scores):
            if first[i] in prices:
                self.assertEqual(first[i], final[i])
                continue
            for action, gain in offer.gains:
                entry = i, prices[action], gain * counts[fr.topic(offer.case.key)]
                candidates.append(entry)
                if action == final[i]:
                    selected.append(entry)
        # Exact two-unit spend. Enumerate both one re-teaching and a
        # pair of independent checks, without calling the allocation code.
        options = [gain for _,price,gain in candidates if price == 2]
        options.extend(x+y for (i,p,x),(j,q,y) in combinations(candidates, 2)
                       if i != j and p+q == 2)
        self.assertEqual(sum(price for _,price,_ in selected), 2)
        self.assertAlmostEqual(sum(gain for _,_,gain in selected), max(options))

    def test_inconsistent_teacher_aborts_before_first_application(self):
        seen, trace = set(), []

        def conflict(seed, group, profile, parent, case, action):
            key = case.key, action
            if key in seen:
                return None
            seen.add(key)
            return True if action == 'check' else fr.ep.TERMS[0]

        with patch.object(fr.fa, 'request', conflict), self.assertRaisesRegex(
                ArithmeticError, 'unequal teacher'):
            self.episode(self.blocks, trace)
        self.assertTrue(all(t == 0 for t,_,_ in trace))

    def test_independent_recount_of_prices_replies_and_applied_outputs(self):
        # Record actual contacts without providing a substitute teacher.
        calls, votes, trace = Counter(), {}, []
        request = fr.fa.request
        original = self.parent.pack()

        def recording(seed, group, profile, parent, case, action):
            reply = request(seed, group, profile, parent, case, action)
            key = case.key, action
            self.assertEqual(votes.setdefault(key, reply), reply)
            calls[key] += 1
            return reply

        with patch.object(fr.fa, 'request', recording):
            rows, _, _, _ = self.episode(self.blocks, trace)
        self.assertEqual(self.parent.pack(), original)
        self.assertEqual(set(rows), {'split','joint','fk','early','adaptive','direct','count','clock'})
        initial = {arm: plan for t,arm,plan in trace if t == 0}
        self.assertEqual(initial['adaptive'], initial['count'])
        self.assertEqual(initial['adaptive'], initial['clock'])
        self.assertIn(initial['fk'], (initial['split'], initial['joint']))
        prices = {'keep':0, 'hold':0, 'check':1, 'teach':2}
        limit = sum(prices[a] for a in initial['split'])
        self.assertEqual(limit, 6)
        tally = Counter()
        base, truth = {}, {}
        usage = Counter(k for b in self.blocks for k in b)
        for w,q in usage:
            base[w,q] = self.parent.ask(fr.ep.SCOPE, 'wiederholung '+fr.ep.ROOTS[w],
                                        q, *fr.ep.TERMS).answer
            truth[w,q] = fr.ep.labels(496,fr.fa.turn_of(q))[w,q]
        for arm, row in rows.items():
            decisions = {t: plan for t,name,plan in trace if name == arm}
            final = decisions[max(decisions)]
            paid = [(c.key,a) for c,a in zip(self.pool,final,strict=True) if prices[a]]
            tally.update(paid)
            self.assertEqual(sum(prices[a] for _,a in paid), limit)
            expected = Counter(paid=limit, missing=sum(votes[k] is None for k in paid),
                               own=final[len(self.cases):].count('check'), teach=final.count('teach'))
            plan = {}
            for t, block in enumerate(self.blocks):
                if t in decisions:
                    plan = {c.key:a for c,a in zip(self.pool,decisions[t],strict=True)}
                for key in block:
                    a = plan.get(key, 'keep')
                    answer = base[key]
                    if a == 'teach':
                        answer = votes[key,a]
                    if a == 'hold' or (a == 'check' and votes[key,a] is not True):
                        answer = None
                    status = 'open' if answer is None else 'right' if answer == truth[key] else 'wrong'
                    expected[status] += 1
                    if usage[key] <= 2:
                        expected['rare_'+status] += 1
                    if base[key] == truth[key]:
                        expected['before_right'] += 1
                        expected['lost'] += int(answer != truth[key])
                    elif base[key] is not None:
                        expected['before_wrong'] += 1
            actual = dict(zip(fr.FIELDS, row, strict=True))
            for field in set(actual)-{'delayed','changed'}:
                self.assertEqual(actual[field], expected[field], (arm,field))
        self.assertEqual(calls, tally)
