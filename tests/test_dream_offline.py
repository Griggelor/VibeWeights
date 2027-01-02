"""Synthetic archives only. No prospective study experience or examiner."""
from collections import Counter
from random import Random
import unittest
from unittest.mock import patch

from vibeweights import dream_offline as offline
from vibeweights.dream_search import START


POOL = tuple(Random(888).sample([f'{i:06b}' for i in range(64)], 32))
PREFIX = tuple((x, int(x.count('1') == 3)) for x in POOL[:16])


def episode(label):
    suffix = tuple(zip(POOL[16:24], map(int, f'{label:08b}'), strict=True))
    return offline.Experience(POOL, PREFIX + suffix)


def errors(mask, rows):
    bits = f'{mask:064b}'[::-1]
    return sum(bits[int(x, 2)] != str(y) for x, y in rows)


class OfflineTest(unittest.TestCase):
    def test_bad_evidence_and_reordered_duplicates(self):
        archive = [episode(i) for i in range(24)]
        rows = archive[0].rows
        for bad in (rows[:-1], rows[:-1]+rows[:1], rows[:-1]+((POOL[23], True),),
                    rows[:-1]+((next(f'{i:06b}' for i in range(64) if f'{i:06b}' not in POOL), 0),)):
            with self.assertRaises(ValueError):
                offline.Experience(POOL, bad)
        with self.assertRaises(ValueError):
            offline.rehearse(archive[:-1], {}, 0)
        archive[-1] = offline.Experience(POOL, rows[::-1])
        with self.assertRaises(ValueError):
            offline.rehearse(archive, {}, 0)

    def test_simulation_cannot_observe_later_replies(self):
        bank = {'old': sum((i.bit_count() == 3) << i for i in range(64))}
        night = episode(0).imagine(START, bank, 1)
        self.assertEqual(night, episode(255).imagine(START, bank, 1))
        self.assertEqual(night.seen, sum(2**int(x, 2) for x, _ in PREFIX))
        # One error is allowed. Two still beat awake here but violate the cap.
        for value, expected, adopt in [(0, (4,0), True), (2, (5,1), True),
                                       (6, (6,2), False), (9, (2,2), False)]:
            with self.subTest(value=value):
                history = episode(value)
                result = offline.assess(history, START, bank, 1)
                self.assertEqual(result['imagined'], night.best[3])
                self.assertEqual(result['losses'], expected)
                self.assertIs(result['adopted'], adopt)
                self.assertEqual(result['head'], result['imagined' if adopt else 'local'])
                self.assertNotEqual(result['imagined'], result['local'])

    def test_real_search_bills_each_episode_once_and_seals_validation(self):
        archive = tuple(episode(i) for i in range(24))
        calls = []
        masks = {}
        original = offline.Experience.imagine

        def observe(history, group, bank, seed):
            self.assertIs(archive[seed], history)
            night = original(history, group, bank, seed)
            calls.append((seed, group, night.best[3]))
            for gene, offer in zip(group, night.proposals, strict=True):
                prior = masks.setdefault((seed, gene), offer[3])
                self.assertEqual(prior, offer[3])
            return night

        with patch.object(offline.Experience, 'imagine', observe):
            learned = offline.rehearse(archive, {}, 0)
        self.assertEqual([i for i,_,_ in calls], list(range(16))*7 + list(range(16,24))*2)
        self.assertEqual(learned.proposals, 128*8*96)
        self.assertEqual(learned.steps, 96*sum(len(gene) for _,group,_ in calls for gene in group))
        self.assertEqual(len(learned.generations), 6)
        population = START
        created = set(START)
        appearances = Counter()
        for scores, total, parents, children in learned.generations:
            self.assertEqual(tuple(g for g,_ in scores), population)
            appearances.update(population)
            for gene, rating in scores:
                # Derive a single score directly from 128 archived answers.
                self.assertEqual(rating, sum(errors(masks[i,gene], archive[i].rows[16:])
                                             for i in range(16)))
            order = sorted(scores, key=lambda pair: (pair[1], len(pair[0]), pair[0]))
            self.assertEqual(parents, tuple(g for g,_ in order[:4]))
            self.assertTrue(created.isdisjoint(children))
            created.update(children)
            population = parents + children
        self.assertGreater(max(appearances.values()), 1)
        self.assertEqual(len(created), 32)
        self.assertCountEqual(population, learned.proposed)
        self.assertEqual(learned.validation, tuple(
            sum(errors(mask, archive[i].rows[16:]) for i,_,mask in calls[start:start+8])
            for start in (112,120)))
        self.assertEqual(learned.validation, (44,25))
        self.assertEqual(learned.released, learned.proposed)
        # Invert only the 64 final validation replies. No parent may change.
        flipped = archive[:16] + tuple(episode(255-i) for i in range(16,24))
        rejected = offline.rehearse(flipped, {}, 0)
        self.assertEqual(rejected.generations, learned.generations)
        self.assertEqual(rejected.proposed, learned.proposed)
        self.assertEqual(rejected.validation, (20,39))
        self.assertEqual(rejected.released, START)

    def test_random_parents_do_not_follow_reward(self):
        def run(invert):
            return offline.rehearse([episode(i ^ invert) for i in range(24)], {},
                                     4, random_parents=True)

        first, second = run(0), run(255)
        self.assertEqual(first.proposed, second.proposed)
        for a,b in zip(first.generations, second.generations, strict=True):
            self.assertEqual(a[2:], b[2:])
            for (p, value), (q, inverse) in zip(a[0], b[0], strict=True):
                self.assertEqual(p,q)
                self.assertEqual(value + inverse, 128)
