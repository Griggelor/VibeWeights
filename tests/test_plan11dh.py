"""Brute-force question sets and observable replies, without the planner's grouping."""
from itertools import combinations, product
from math import exp, fsum, prod
import unittest

import numpy as np

from vibeweights.certain11dh import decide
from vibeweights.open11df import Case
from vibeweights.plan11dh import plan


A = (('Al', 'calls', 'Bo', False), ('Bo', 'helps', 'Al', True))
B = (('Al', 'runs', 'Bo', True), ('Al', 'meets', 'Bo', False))
X = ('Al', 'phones', 'Bo')
Y = ('Bo', 'aids', 'Al')
Z = ('Al', 'greets', 'Bo')
CASES = (
    Case(A, (X, Y), False),
    Case(A[::-1], (Y, X, Y), True),
    Case(A, (X, X[::-1]), False),
    Case(A, (A[0][:3], Y), False),
    Case(B, (Z,), True),
    Case(B, (Z, B[0][:3]), False),
    Case(B, (), False),
)


def _counts():
    table = np.zeros((32, 4), dtype='<u4')
    for base, labels in [(4, [2, 1, 0, 3]), (8, [2, 0, 1, 3]),
                         (20, [2, 0, 1, 3]), (24, [2, 1, 0, 3])]:
        for offset, label in enumerate(labels):
            table[base+offset, label] = 3
    return table


def _score(rule, word):
    return {('calls', 'phones'): 2.8, ('helps', 'phones'): 1.1,
            ('calls', 'aids'): 1.25, ('helps', 'aids'): 2.1,
            ('runs', 'greets'): -.4, ('meets', 'greets'): 3.25}[rule, word]


def _questions(cases):
    pairs = set()
    for case in cases:
        rules = {r[1] for r in case.rules}
        words = {f[1] for f in case.facts}
        pairs.update(product(rules, words - rules))
    return sorted(pairs)


def _replies(case, subset, score):
    # Explicitly generate all readings before restricting to the chosen binary questions.
    rules = [r[1] for r in case.rules]
    meanings = [*rules, None]
    terms = sorted({f[1] for f in case.facts} - set(rules))
    probabilities = {}
    for w in terms:
        weights = [1., 1., 1.] if score is None else [
            exp(2*score(rules[0], w)), exp(2*score(rules[1], w)), exp(4)]
        probabilities[w] = dict(zip(meanings, (x/sum(weights) for x in weights)))
    for assignment in product(meanings, repeat=len(terms)):
        reading = dict(zip(terms, assignment))
        mass = prod(probabilities[w][v] for w, v in reading.items())
        replies = {(r, w): reading[w] == r for r, w in subset if w in reading and r in rules}
        yield mass, replies


def _evaluate(cases, table, subset, score):
    polar, total = [], []
    for case in cases:
        for mass, evidence in _replies(case, subset, score):
            value = decide(case, table, evidence)
            if value is not None:
                total.append(mass)
                if value in (0, 1):
                    polar.append(mass)
    return fsum(polar), fsum(total)


class Planning(unittest.TestCase):
    def check_all(self, cases, table, score):
        keys = _questions(cases)
        for budget in range(len(keys)+1):
            with self.subTest(budget=budget, weighted=score is not None):
                values = {s: _evaluate(cases, table, s, score) for s in combinations(keys, budget)}
                # Allow multiple equally good sets. Verify the actual chosen subset as well.
                best = max(values.values(), key=lambda pair: tuple(round(x, 9) for x in pair))
                selected, polar, total = plan(cases, table, score, budget)
                self.assertIs(type(selected), tuple)
                self.assertIn(selected, values)
                np.testing.assert_allclose((polar, total), best, rtol=0., atol=1e-8)
                np.testing.assert_allclose((polar, total), values[selected], rtol=0., atol=1e-8)
                reordered = tuple(Case(c.rules, c.facts[::-1], c.negative) for c in cases[::-1])
                again, p, t = plan(reordered, table, score, budget)
                self.assertEqual(selected, again)
                np.testing.assert_allclose((polar, total), (p, t), rtol=0., atol=1e-8)

    def test_uniform_and_weighted_against_every_subset(self):
        self.assertEqual(len(_questions(CASES)), 6)
        for score in (None, _score):
            self.check_all(CASES, _counts(), score)

    def test_no_award_for_missing_or_ambiguous_learned_rows(self):
        counts = _counts()
        counts[8] = 0
        counts[9, 3] = 12
        self.check_all(CASES[:4], counts, _score)

    def test_literal_only_and_no_review(self):
        cases = (Case(A, (A[0][:3],), False), Case(A, (), False))
        self.assertEqual(plan(cases, _counts(), None, 0), ((), 1., 2.))
        with self.assertRaises(ValueError):
            plan(cases, _counts(), None, 1)

    def test_reject_shared_candidate_and_invalid_budgets(self):
        mixed = (A[0], B[0])
        overlapping = (Case(A, (X,), False), Case(mixed, (X,), True))
        with self.assertRaises(ValueError):
            plan(overlapping, _counts(), None, 1)
        for budget in (-1, 7, True, 1.):
            with self.assertRaises(ValueError):
                plan(CASES, _counts(), None, budget)
        too_many = tuple(('Al', verb, 'Bo') for verb in ('a', 'b', 'c', 'd', 'e'))
        maximum = (Case(A, too_many[:4], False),)
        questions, polar, total = plan(maximum, _counts(), None, 8)
        self.assertEqual(list(questions), _questions(maximum))
        self.assertAlmostEqual(polar, 1 - (2/3)**4)
        self.assertAlmostEqual(total, 1.)
        with self.assertRaises(ValueError):
            plan((Case(A, too_many, False),), _counts(), None, 1)
