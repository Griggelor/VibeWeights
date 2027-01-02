"""Private search controls. All observations and old concepts are synthetic."""
from dataclasses import FrozenInstanceError, replace
import unittest
from unittest.mock import patch

from vibeweights import dream_search as ds


X = tuple(f'{19*i % 64:06b}' for i in range(64))
A = 0xD94280FAE59A7E31
MEMORY = {'z': A, 'a': A, 'q': A ^ 3, 'd': A ^ 246, 'e': A ^ 65535}
ROWS = tuple((x, (A >> int(x, 2)) & 1) for x in X[:16])
AVAILABLE, CHECKS = X[16:28], X[28:32]


def night(pop=ds.START, memory=MEMORY):
    return ds.sleep(pop, memory, ROWS, AVAILABLE, 0, 6401)


def feedback(dream, label):
    return tuple((x, label) for x in dream.questions + CHECKS)


def rank(mask):
    # Count each undirected cube edge from the endpoint with a zero.
    bits = f'{mask:064b}'[::-1]
    errors = sum(int(bits[int(x, 2)]) != y for x, y in ROWS)
    edges = sum(bits[i] != bits[i + step] for i in range(64)
                for step in (1, 2, 4, 8, 16, 32) if not i & step)
    return errors, edges, mask


def reward(mask, observations):
    # Each control is worth two votes, each challenge one.
    return sum(weight if int(f'{mask:064b}'[::-1][int(x, 2)]) == y else -weight
               for weight, (x, y) in zip((1,)*4 + (2,)*4, observations, strict=True))


class SearchTest(unittest.TestCase):
    def test_equal_trial_budget_and_actual_winners(self):
        real_apply = ds.apply
        first = night()
        replies = feedback(first, 1)
        for mode in ('fixed', 'random', 'learn'):
            pop, _ = ds.evolve(first, replies, {}, 6401, mode)
            trace = []

            def record(op, a, b, rng):
                mask = real_apply(op, a, b, rng)
                trace.append((op, a, mask))
                return mask

            with patch.object(ds, 'apply', record):
                dream = night(pop)
            self.assertEqual(dream.steps, len(trace))
            self.assertEqual(dream.steps, 96 * sum(map(len, pop)))
            calls = iter(trace)
            distinct = set()
            for slot, gene in enumerate(pop):
                outcomes = set()
                for _ in range(96):
                    last = None
                    for expected in gene:
                        op, a, mask = next(calls)
                        self.assertEqual(op, expected)
                        if last is not None:
                            self.assertEqual(a, last)
                        last = mask
                    outcomes.add(last)
                distinct.update(outcomes)
                errors, edges, winner = min(map(rank, outcomes))
                self.assertEqual(dream.proposals[slot][:4], (errors, edges, slot, winner))
            self.assertEqual(dream.size, len(distinct))
            self.assertIsNone(next(calls, None))

    def test_sources_deduplication_and_replacement(self):
        dream = night()
        self.assertEqual(dream, night(memory={k: MEMORY[k] for k in 'edqa'}))
        self.assertEqual(dream.recalled, tuple(sorted('aqde', key=lambda k: rank(MEMORY[k]))[:3]))
        self.assertTrue(any(len(p[4]) == 2 for p in dream.proposals))
        self.assertTrue(all(set(p[4]) <= set('aqde') for p in dream.proposals))
        for d in (night(memory={}), night(tuple(g + ('count',) for g in ds.START)),
                  night(tuple(g + ('threshold', 'negate') for g in ds.START))):
            self.assertTrue(all(not p[4] for p in d.proposals))

    def test_questions_from_distinct_frozen_forecasts(self):
        dream = night()
        self.assertEqual(dream, ds.sleep(ds.START, MEMORY, ROWS[::-1], AVAILABLE[::-1], 0, 6401))
        votes = {0, *(p[3] for p in dream.proposals)}
        self.assertLess(len(votes), 1 + len(dream.proposals))
        anchors = list(X[:16])
        remaining = set(AVAILABLE)
        for x in dream.questions:
            def priority(point):
                j = int(point, 2)
                yes = sum(int(f'{m:064b}'[::-1][j]) for m in votes)
                distance = min(sum(u != v for u, v in zip(point, a)) for a in anchors)
                return (-(dream.best[3] >> j & 1), -min(yes, len(votes)-yes), -distance, point)
            self.assertEqual(x, min(remaining, key=priority))
            anchors.append(x)
            remaining.remove(x)
        self.assertEqual(len(remaining), 8)
        with self.assertRaises(FrozenInstanceError):
            dream.questions = CHECKS

    def test_opposite_evidence_changes_selection_not_random_control(self):
        # Selection advantage on the paid examples only, no transfer claim.
        dream = night()
        selected, controls, gains = [], [], []
        for label in (0, 1):
            replies = feedback(dream, label)
            expected = {g: reward(p[3], replies)
                        for g, p in zip(ds.START, dream.proposals, strict=True)}
            self.assertEqual(ds.evolve(dream, replies, {}, 6401, 'fixed'), (ds.START, expected))
            random_pop, _ = ds.evolve(dream, replies, {}, 6401, 'random')
            pop, credit = ds.evolve(dream, replies, {}, 6401)
            parents = pop[:4]
            self.assertEqual(list(parents), sorted(ds.START, key=lambda g: (-expected[g], len(g)))[:4])
            self.assertEqual(credit, {g: expected[g] for g in parents})
            gains.append(sum(credit.values()) - sum(expected[g] for g in random_pop[:4]))
            self.assertGreater(2 * sum(credit.values()), sum(expected.values()))
            self.assertEqual(len(set(pop) - set(ds.START)), 4)
            self.assertEqual(len(night(pop).proposals), 8)
            selected.append(set(parents))
            controls.append(random_pop)
        self.assertGreaterEqual(min(gains), 0)  # Random may pick exactly the same parents.
        self.assertGreater(sum(gains), 0)
        self.assertNotEqual(*selected)
        self.assertEqual(*controls)
        self.assertTrue(any(len(g) > max(map(len, ds.START)) for g in pop))
        self.assertEqual(dream, night())

    def test_only_real_feedback_earns_credit(self):
        dream = night()
        fake = replace(dream, proposals=tuple((16-p[0], 192-p[1], *p[2:])
                                             for p in dream.proposals))
        prior = {ds.START[0]: 8, ds.START[3]: -4}
        replies = tuple((x, i//4) for i, (x, _) in enumerate(feedback(dream, 0)))
        self.assertEqual(ds.evolve(dream, replies, prior, 7), ds.evolve(fake, replies, prior, 7))
        _, scores = ds.evolve(dream, replies, prior, 7, 'fixed')
        self.assertEqual(scores[ds.START[0]], 6 + reward(dream.proposals[0][3], replies))
        self.assertEqual(scores[ds.START[3]], -3 + reward(dream.proposals[3][3], replies))
        self.assertEqual(prior, {ds.START[0]: 8, ds.START[3]: -4})
        for invalid in ((), replies[:4], replies[::-1], replies[:7] + replies[:1],
                        replies[:7] + ((CHECKS[-1], True),)):
            with self.assertRaises(ValueError):
                ds.evolve(dream, invalid, prior, 7)

    def test_training_rows_cannot_earn_credit_twice(self):
        dream = night()
        with self.assertRaises(ValueError):
            ds.evolve(dream, feedback(dream, 1)[:4] + ROWS[:4], {}, 1)

    def test_single_pass_observations(self):
        self.assertEqual(night(), ds.sleep(ds.START, MEMORY, iter(ROWS), AVAILABLE, 0, 6401))
        with self.assertRaises(ValueError):
            ds.sleep(ds.START, MEMORY, iter(ROWS), AVAILABLE + X[:1], 0, 6401)
        with self.assertRaises(ValueError):
            ds.sleep(ds.START, MEMORY, (), AVAILABLE, 0, 6401)

    def test_invalid_questions_evidence_and_genomes(self):
        for bad in ((), ('unknown',), ds.START[1]):
            with self.assertRaises(ValueError):
                night((bad,) + ds.START[1:])
        for available in (AVAILABLE[:3], AVAILABLE + X[:1], AVAILABLE * 2):
            with self.assertRaises(ValueError):
                ds.sleep(ds.START, {}, ROWS, available, 0, 1)
        for rows in (ROWS * 2, ROWS + ((X[32], 2),), (('2', 0),)):
            with self.assertRaises(ValueError):
                ds.sleep(ds.START, {}, rows, AVAILABLE, 0, 1)
