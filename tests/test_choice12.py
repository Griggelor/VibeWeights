"""Synthetic lessons only. No recording, examiner, or model is required."""
import json
import unittest

from vibeweights.choice12 import Student, shop
from vibeweights.growth12 import digest, encode, infer


DOMAIN = [format((i * 23 + 5) % 64, '06b') for i in range(64)]
TRAIN, EXTRA, UNSEEN = DOMAIN[:24], DOMAIN[24:32], DOMAIN[32:]
OLD = dict(kind='linear', weights=[1, 0, 0, 0, 0, 0], bias=0)


def target(x):
    return int(x[4] == x[2])


def hint(x):
    return 17 - 6 * target(x)


class TestChoice(unittest.TestCase):
    def test_keep_does_not_transfer_credit(self):
        for policy in ('select', 'replace', 'last', 'pooled'):
            with self.subTest(policy=policy):
                pupil = Student(TRAIN, EXTRA, incumbent=OLD)
                first = pupil.visit('one', hint, target, budget=2, policy=policy)
                self.assertEqual(first['outcome'], 'adopt')
                self.assertEqual(first['origin'], 'one')
                self.assertEqual([infer(pupil.head, x) for x in UNSEEN], list(map(target, UNSEEN)))
                later = pupil.visit('two', hint, target, budget=1, policy=policy)
                self.assertEqual(later['head'], first['head'])
                self.assertEqual(later['outcome'], 'keep')
                self.assertEqual(later['origin'], 'one')

    def test_missing_does_not_erase_prior_verdict(self):
        pupil = Student(TRAIN, EXTRA, incumbent=OLD)
        answers = iter([1, None])
        result = pupil.visit('self', None, lambda x: next(answers), budget=2)
        self.assertEqual(result['outcome'], 'missing')
        a, b = result['questions']
        self.assertEqual(pupil.labels, {})
        self.assertEqual(pupil.head, OLD)
        self.assertEqual(pupil.pending, {a: 1})
        retry = Student.load(pupil.dump(), TRAIN, EXTRA)
        later = retry.visit('self', None, lambda x: 0, budget=3)
        self.assertTrue({a, b}.isdisjoint(later['questions']))
        self.assertEqual(infer(retry.head, a), 1)
        self.assertEqual(retry.labels[a], 1)
        self.assertEqual(retry.pending, {})

    def test_protection_compared_with_unprotected(self):
        decisions = {}
        for mode in ('select', 'replace'):
            pupil = Student(TRAIN, EXTRA, incumbent=OLD)
            decisions[mode] = pupil.visit('one', hint, lambda x: int(x[0]), policy=mode)
            q, = decisions[mode]['questions']
            # The first challenger has the opposite polarity of the target.
            self.assertNotEqual(int(q[0]), 1 - target(q))
            self.assertEqual(infer(pupil.head, q), int(q[0]))
        self.assertEqual(decisions['select']['questions'], decisions['replace']['questions'])
        self.assertEqual(decisions['select']['head'], OLD)
        self.assertNotEqual(decisions['replace']['head'], OLD)

    def test_accounting_actual_calls_and_boundaries(self):
        for mode, signal, budget, expected in (
                ('select', hint, 0, 0), ('local', hint, 2, 0),
                ('select', lambda x: 7, 2, 8), ('fixed', hint, 2, 12),
                ('select', hint, 2, 24), ('all', lambda x: 7, 2, 24)):
            with self.subTest(mode=mode, expected=expected):
                reads, asks = [], []
                pupil = Student(TRAIN, EXTRA, incumbent=OLD)
                row = pupil.visit('one', lambda x: reads.append(x) or signal(x),
                                  lambda x: asks.append(x) or target(x),
                                  budget=budget, policy=mode)
                self.assertEqual(reads, TRAIN[:expected])
                self.assertEqual(row['reads'], len(reads))
                self.assertEqual(row['questions'], asks)
                self.assertEqual(len(set(asks)), budget)
                self.assertEqual(len(asks), budget)
                self.assertTrue(set(asks) <= set(TRAIN + EXTRA))
                self.assertEqual(pupil.labels, {q: target(q) for q in asks})

    def test_restart_replays_next_visits_and_preserves_every_verdict(self):
        pupil = Student(TRAIN, EXTRA, incumbent=OLD)
        pupil.visit('a', hint, target, budget=2)
        restored = Student.load(pupil.dump(), TRAIN, EXTRA)
        self.assertEqual(restored.dump(), pupil.dump())
        with self.assertRaises(ValueError):
            restored.visit('a', self.fail, self.fail)
        confirmed = pupil.labels
        for source in ('b', 'c', 'd'):
            def misleading(x):
                return int(x[1])
            row = pupil.visit(source, misleading, target, budget=2)
            self.assertEqual(restored.visit(source, misleading, target, budget=2), row)
            self.assertEqual(restored.dump(), pupil.dump())
            self.assertFalse(confirmed.keys() & set(row['questions']))
            confirmed.update({x: target(x) for x in row['questions']})
            self.assertEqual(restored.labels, confirmed)
            head = json.loads(json.dumps(restored.head))
            self.assertEqual(set(head), {'kind', 'weights', 'bias'})
            for x in DOMAIN:
                self.assertEqual(infer(head, x), target(x))
            head['weights'].clear()
            restored.labels.clear()
            self.assertEqual(restored.dump(), pupil.dump())

    def test_invalid_callbacks_are_atomic_and_guard_clears(self):
        pupil = Student(TRAIN, EXTRA, incumbent=OLD)
        before = pupil.dump()
        for bad in (None, float('nan'), float('inf'), True, '1', 10**80):
            with self.subTest(read=bad), self.assertRaises(ValueError):
                pupil.visit('one', lambda x: bad, self.fail)
            self.assertEqual(pupil.dump(), before)
        for bad in (True, -1, 2, 1.0, '0'):
            answers = iter([1, bad])
            with self.subTest(ask=bad), self.assertRaises(ValueError):
                pupil.visit('one', hint, lambda x: next(answers), budget=2)
            self.assertEqual(pupil.dump(), before)
        with self.assertRaises(ValueError):
            pupil.visit('one', hint, lambda x: pupil.visit('self', None, target))
        self.assertEqual(pupil.dump(), before)
        pupil.visit('one', hint, target)
        self.assertEqual(len(pupil.labels), 1)

    def test_checkpoint_semantics_even_with_recomputed_checksum(self):
        pupil = Student(TRAIN, EXTRA, incumbent=OLD)
        pupil.visit('one', hint, target, budget=2)
        raw = pupil.dump()
        with self.assertRaises(ValueError):
            Student.load(raw, TRAIN[::-1], EXTRA)
        with self.assertRaises(ValueError):
            Student.load(raw, TRAIN[:-1], TRAIN[-1:] + EXTRA)
        for bad in (raw[:-1], raw + b' ', raw.replace(b'one', b'two')):
            with self.assertRaises(ValueError):
                Student.load(bad, TRAIN, EXTRA)
        for key, value in (('index', True), ('index', -1), ('index', None),
                           ('origin', 'unknown'), ('sources', ['one', 'one']),
                           ('used', []), ('labels', [[-1, 0]]), ('used', [True])):
            packet = json.loads(raw)
            packet['body'][key] = value
            packet['checksum'] = digest(packet['body'])
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                Student.load(encode(packet), TRAIN, EXTRA)
        packet = json.loads(raw)
        packet['body']['labels'][0][1] ^= 1
        packet['checksum'] = digest(packet['body'])
        with self.assertRaises(ValueError):
            Student.load(encode(packet), TRAIN, EXTRA)

    def test_shop_pays_for_all_surveys_without_duplicate_reads(self):
        pupil = Student(TRAIN, EXTRA, incumbent=OLD)
        before = pupil.dump()
        names = ('idle', 'signal', 'other', 'silent')
        for order in (names, names[::-1]):
            for limit in (0, 1):
                calls, checks = [], []

                def read(name, x):
                    calls.append((name, x))
                    return hint(x) if name == 'signal' else 999

                after, path = shop(pupil, order, read, lambda x: checks.append(x) or target(x),
                                   refinements=limit)
                self.assertEqual(pupil.dump(), before)
                self.assertEqual(path[0]['source'], 'signal')
                self.assertEqual(len(path), 4)
                self.assertEqual({row['source'] for row in path}, set(names))
                self.assertEqual(len(calls), 32 + 16 * limit)
                self.assertEqual(len(calls), len(set(calls)))
                for row in path:
                    actual = [x for name, x in calls if name == row['source']]
                    self.assertEqual(actual, TRAIN[:row['reads']])
                self.assertEqual(checks, [q for row in path for q in row['questions']])
                self.assertEqual(len(set(checks)), len(checks))
                self.assertEqual(after.labels, {q: target(q) for q in checks})
                self.assertEqual(after.head, path[-1]['head'])

    def test_shop_rejects_bad_offers_before_read_and_rolls_back_on_abort(self):
        pupil = Student(TRAIN, EXTRA, incumbent=OLD)
        before = pupil.dump()
        for offers in (('a', 'a'), ('a', 'self'), ('a', '')):
            with self.assertRaises(ValueError):
                shop(pupil, offers, self.fail, self.fail)
        answers = iter([1, 2])
        with self.assertRaises(ValueError):
            shop(pupil, ('a', 'b'), lambda name, x: hint(x), lambda x: next(answers))
        self.assertEqual(pupil.dump(), before)

    def test_wrong_but_consistent_verdict_is_not_detectable(self):
        pupil = Student(TRAIN, EXTRA, incumbent=OLD)
        row = pupil.visit('one', hint, lambda x: 1 - target(x))
        q, = row['questions']
        self.assertNotEqual(infer(pupil.head, q), target(q))
        self.assertEqual(pupil.labels[q], 1 - target(q))
        pupil.visit('two', hint, target, budget=3)
        self.assertNotEqual(infer(pupil.head, q), target(q))
