"""Independent score oracle and immutable review histories for EF3."""
from dataclasses import replace
from itertools import product
from random import Random
from unittest import TestCase

from vibeweights.alias11ef import Lexicon
from vibeweights.inquiry11ef3 import Review, propose
from vibeweights.mutual11ef2 import Links


CUES = ('amber', 'birch', 'copper', 'dune')
TERMS = ('elm', 'fern', 'gold', 'hill', 'ivy')


def matrix(rows):
    return Lexicon(TERMS[:len(rows[0])], CUES[:len(rows)],
                   bytes(n % 256 for row in rows for n in row))


def oracle(sources, budget):
    """Compare every cell against every other cell on each original axis."""
    height, width = len(sources[0]), len(sources[0][0])
    ranks = {}
    for i, j in product(range(height), range(width)):
        passed = gap = similarity = 0
        for rows in sources:
            value = rows[i][j]
            horizontal = [value - rows[i][c] for c in range(width) if c != j]
            vertical = [value - rows[r][j] for r in range(height) if r != i]
            passed += int(value >= 13 and all(d >= 6 for d in horizontal + vertical))
            gap += min(min(horizontal), min(vertical))
            similarity += value
        ranks[CUES[i], TERMS[j]] = (-passed, -gap, -similarity, CUES[i], TERMS[j])
    result = []
    for _ in range(budget):
        cue, term = min(ranks, key=ranks.get)
        result.append((cue, term))
        ranks = {k: v for k, v in ranks.items() if k[0] != cue and k[1] != term}
    return result


def questions(review, approved):
    result = []
    for _ in review.order:
        pair = review.next_pair()
        result.append(pair)
        review = review.answer(pair, approved)
    return result


class InquiryTest(TestCase):
    def test_explicit_competitors_rectangles_and_source_order(self):
        rng = Random(113)
        for height, width in ((2, 5), (4, 2), (3, 3), (4, 5)):
            for _ in range(24):
                values = (-127, -80, 0, 7, 8, 12, 13, 14, 19, 20, 126, 127)
                a, b = [[[rng.choice(values) for _ in range(width)]
                         for _ in range(height)] for _ in range(2)]
                for raw in ((a,), (a, b)):
                    tables = tuple(map(matrix, raw))
                    packed = [t.pack() for t in tables]
                    n = min(height, width)
                    expected = oracle(raw, n)
                    review = propose(tables, n)
                    self.assertEqual(review, propose(tables[::-1], n))
                    self.assertEqual(questions(review, False), expected)
                    self.assertEqual(questions(review, True), expected)
                    self.assertEqual(questions(propose(tables, n-1), False), expected[:-1])
                    self.assertEqual([t.pack() for t in tables], packed)

    def test_boundary_and_ties(self):
        # A low absolute score has a larger gap. It wins only if the other
        # cell fails the score floor or one of its two minimum gaps.
        for value, row, col in product((12, 13), (5, 6), (5, 6)):
            table = matrix(((value, value-row, -127),
                            (value-col, 7, -127), (-127, -127, 11)))
            expected = ('amber', 'elm') if (value, row, col) == (13, 6, 6) else ('copper', 'gold')
            self.assertEqual(propose((table,), 1).next_pair(), expected)
        tied = matrix(((127, 127, 127), (127, 127, 127)))
        self.assertEqual(questions(propose((tied, tied), 2), False),
                         [('amber', 'elm'), ('birch', 'fern')])
        zero = propose((tied,), 0)
        self.assertIsNone(zero.next_pair())
        self.assertEqual(zero.confirmed().pairs, ())
        with self.assertRaises(ValueError):
            zero.answer(None, True)

    def test_revisions_on_noncanonical_question_order_preserve_all_prefixes(self):
        table = matrix(((0, 0, 40), (70, 0, 0), (0, 55, 0)))
        start = propose((table,), 3)
        self.assertEqual(start.order, (1, 2, 0))
        pairs = [('birch', 'elm'), ('copper', 'fern'), ('amber', 'gold')]
        nodes = [start]
        snapshots = [start.confirmed().pack()]
        for pair, decision in zip(pairs, (False, True, True), strict=True):
            self.assertEqual(nodes[-1].next_pair(), pair)
            nodes.append(nodes[-1].answer(pair, decision))
            snapshots.append(nodes[-1].confirmed().pack())
        self.assertEqual([n.confirmed().pairs for n in nodes],
                         [(), (), ((2, 1),), ((0, 2), (2, 1))])
        last = nodes[-1]
        self.assertIsNone(last.next_pair())
        for i, flag in enumerate(last.replies):
            changed = last.revise(i, not flag)
            self.assertNotEqual(changed.confirmed().pack(), snapshots[-1])
            self.assertEqual(changed.revise(i, flag).confirmed().pack(), snapshots[-1])
            self.assertIsNone(changed.next_pair())
        self.assertEqual(last.revise(0, True).confirmed(), start.offers)
        self.assertEqual(nodes[1].revise(0, True).next_pair(), pairs[1])
        self.assertEqual([n.confirmed().pack() for n in nodes], snapshots)
        self.assertEqual([n.replies for n in nodes], [(), (False,), (False, True), (False, True, True)])

    def test_reject_invalid_plans(self):
        table = matrix(((0, 70), (40, 0)))
        for budget in (-1, 3, 1.0, False, True, None):
            with self.assertRaises(ValueError):
                propose((table,), budget)
        for tables in ([], (), [table], (None,), (matrix(((1, 2),)),),
                       (matrix(((1,), (2,))),), (table, replace(table, cues=('apple', 'birch'))),
                       (table, replace(table, terms=('elm', 'gold')))):
            with self.assertRaises(ValueError):
                propose(tables, 1)
        links = Links(table.terms, table.cues, ((0, 1), (1, 0)))
        for order in ((1,), [1, 0], (False, 1), (0, 0), (0, 2), (-1, 0)):
            with self.assertRaises(ValueError):
                Review(links, order)
        for replies in ([True], (1,), ('yes',), (True, False, False)):
            with self.assertRaises(ValueError):
                Review(links, (1, 0), replies)
        with self.assertRaises(ValueError):
            Review(table, (1, 0))

    def test_reject_wrong_pair_nonboolean_reply_and_unanswered_revision(self):
        start = propose((matrix(((0, 70), (40, 0))),), 2)
        pair = start.next_pair()
        once = start.answer(pair, False)
        done = once.answer(once.next_pair(), True)
        for bad in (None, 0, 1, 'yes', (), 1.0):
            with self.assertRaises(ValueError):
                start.answer(pair, bad)
            with self.assertRaises(ValueError):
                once.revise(0, bad)
        for bad in (None, list(pair), pair[::-1], once.next_pair(), pair + ('extra',)):
            with self.assertRaises(ValueError):
                start.answer(bad, True)
        for review in (once, done):
            with self.assertRaises(ValueError):
                review.answer(pair, True)
        for bad in (True, False, -1, 1, 0.0, None):
            with self.assertRaises(ValueError):
                once.revise(bad, True)
        self.assertEqual(once.replies, (False,))
        self.assertEqual(done.confirmed().pairs, ((1, 0),))
