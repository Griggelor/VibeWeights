"""Enumerate worlds explicitly using directed events and independent conclusion semantics."""
from itertools import product
from math import exp, prod
import unittest

import numpy as np

from vibeweights.open11df import BACKGROUND, Case, Result, Similarity, infer


RULES = (('Al', 'pushes', 'Bo', False), ('Bo', 'helps', 'Al', True))
FIRST = ('Al', 'nudges', 'Bo')
SECOND = ('Bo', 'aids', 'Al')


def _training():
    # Physical row offsets for opposite rule signs. Columns encode YES/NO/OPEN/BOTH.
    table = np.zeros((32, 4), dtype='<u4')
    for base, labels in [(4, [2, 1, 0, 3]), (8, [2, 0, 1, 3]),
                         (20, [2, 0, 1, 3]), (24, [2, 1, 0, 3])]:
        for offset, label in enumerate(labels):
            table[base+offset, label] = 7
    return table


def _score(rule, word):
    values = {'nudges': (2., .25), 'aids': (-.5, 2.5), 'sees': (1.75, 1.75),
              'meets': (2.125, 3.25)}
    return values[word][int(rule == 'helps')]


def _enumerate(case):
    # Draw once per distinct verb. Reuse its meaning in every observed occurrence.
    words = sorted({verb for _, verb, _ in case.facts})
    meanings = [r[1] for r in case.rules] + [None]
    probabilities = {}
    for word in words:
        if word in meanings:
            probabilities[word] = {m: float(word == m) for m in meanings}
        else:
            weights = {m: exp(2*_score(m, word)) if m else exp(4) for m in meanings}
            probabilities[word] = {m: v/sum(weights.values()) for m, v in weights.items()}
    result = np.zeros(5)
    for choices in product(meanings, repeat=len(words)):
        reading = dict(zip(words, choices))
        probability = prod(probabilities[w][m] for w, m in reading.items())
        events = {(a, reading[w], b) for a, w, b in case.facts}
        consequences = {neg for a, v, b, neg in case.rules if (a, v, b) in events}
        label = {(True, False): 0, (False, True): 1, (False, False): 2, (True, True): 3}[
            case.negative in consequences, (not case.negative) in consequences]
        result[label] += probability
    return result


class OpenBinding(unittest.TestCase):
    def test_explicit_worlds_mixed_roles_reordering_and_repeated_predicates(self):
        observations = (FIRST, SECOND, ('Bo', 'nudges', 'Al'), ('Al', 'sees', 'Bo'),
                        ('Bo', 'meets', 'Al'), ('Al', 'pushes', 'Bo'))
        for n, query, reverse, negate in product(range(7), (False, True), (False, True), (False, True)):
            rules = tuple((a, v, b, flag != negate) for a, v, b, flag in RULES)
            if reverse:
                rules = rules[::-1]
            facts = observations[:n]
            case = Case(rules, facts, query)
            answer = infer(case, _training(), _score)
            np.testing.assert_allclose(answer.mass, _enumerate(case), rtol=0., atol=2e-15)
            self.assertEqual(answer, infer(Case(rules, facts[::-1]*2, query), _training(), _score))
            self.assertEqual(answer, infer(case, _training(), _score, evidence={}))

    def test_empty_observations_open_is_not_abstention(self):
        def forbidden(*args):
            self.fail('unexpected semantic lookup')

        table = _training()
        case = Case(RULES, (), False)
        result = infer(case, table, forbidden)
        self.assertEqual(result.mass, (0., 0., 1., 0., 0.))
        self.assertEqual(result.decision, 2)
        for ambiguous in (False, True):
            table[8] = [1, 0, 9, 0] if ambiguous else 0
            unresolved = infer(case, table, forbidden)
            self.assertEqual(unresolved.mass, (0., 0., 0., 0., 1.))
            self.assertIsNone(unresolved.decision)
        case = Case(RULES, (FIRST, SECOND), False)
        self.assertEqual(infer(case, _training(), forbidden, 'identity').decision, 2)
        literal = Case(RULES, tuple(r[:3] for r in RULES), True)
        self.assertEqual(infer(literal, _training(), forbidden).decision, 3)

    def test_forced_tie_is_between_complete_permutations(self):
        # The direct reading activates both rules, the crossed one neither.
        for facts in ((FIRST, SECOND), (SECOND, FIRST), (SECOND, FIRST, FIRST)):
            case = Case(RULES, facts, False)
            tied = infer(case, _training(), lambda a, b: 0., 'forced')
            self.assertEqual(tied.mass, (0., 0., .5, .5, 0.))
            self.assertIsNone(tied.best)
            self.assertIsNone(tied.decision)
            weighted = infer(case, _training(), _score, 'forced')
            direct = exp(2*(2. + 2.5))
            crossed = exp(2*(.25 - .5))
            np.testing.assert_allclose(weighted.mass, (0., 0., crossed/(direct+crossed),
                                                        direct/(direct+crossed), 0.), atol=1e-15, rtol=0.)
            self.assertEqual(weighted.decision, 3)
            self.assertEqual(infer(case, _training(), lambda a, b: -_score(a, b), 'forced').decision, 2)

    def test_single_forced_observation_keeps_both_meanings(self):
        case = Case(RULES, (FIRST,), False)
        forced = infer(case, _training(), _score, 'forced')
        first = exp(4) / (exp(4) + exp(.5))
        np.testing.assert_allclose(forced.mass, (first, 0., 1-first, 0., 0.), atol=1e-15, rtol=0.)

    def test_literal_match_is_fixed_even_against_an_extreme_forced_score(self):
        case = Case(RULES, (RULES[0][:3], SECOND), False)

        def adversarial(rule, verb):
            return 100. if rule == 'pushes' else 0.

        self.assertEqual(infer(case, _training(), adversarial, 'forced').decision, 3)

    def test_two_senses_are_not_two_independent_observations(self):
        case = Case(RULES, (FIRST, FIRST[::-1])*32, False)
        result = infer(case, _training(), lambda a, b: 2.)
        np.testing.assert_allclose(result.mass, [1/3, 1/3, 1/3, 0, 0])
        self.assertIsNone(result.best)
        yes, no = ('pushes', 'nudges'), ('helps', 'nudges')
        for evidence, label in [({yes: True}, 0), ({no: True}, 1), ({yes: False, no: False}, 2)]:
            answer = infer(case, _training(), _score, evidence=evidence)
            self.assertEqual(answer.decision, label)
            self.assertEqual(answer.confidence, 1.)
        partial = infer(case, _training(), lambda a, b: 2., evidence={yes: False})
        self.assertEqual(partial.mass, (0., .5, .5, 0., 0.))
        for evidence in ({yes: True, no: True}, {yes: 1}, {no: 'unknown'}, []):
            with self.assertRaises(ValueError):
                infer(case, _training(), _score, evidence=evidence)
        with self.assertRaises(ValueError):
            infer(case, _training(), _score, 'forced', evidence={yes: False})

    def test_confidence_threshold_and_unresolved_competitor(self):
        self.assertEqual(Result((.8, .2, 0., 0., 0.), ()).decision, 0)
        self.assertIsNone(Result((.799, .201, 0., 0., 0.), ()).decision)
        self.assertIsNone(Result((.5, 0., 0., 0., .5), ()).best)
        self.assertIsNone(Result((0., 0., .4, 0., .6), ()).best)

    def test_bad_cases_and_uncertain_scores(self):
        for facts in ([FIRST], (FIRST,)*65, (('Al', 'nudges', 'Al'),),
                      (('Al', 'nudges', 'Cy'),), (('Al', 'Nudges', 'Bo'),),
                      (('Al', 'x'*65, 'Bo'),), (('Al', 'go es', 'Bo'),)):
            with self.assertRaises(ValueError):
                Case(RULES, facts, False)
        for rules in (RULES[:1], (RULES[0], RULES[0]), (RULES[0], (*RULES[1][:3], False)),
                      (RULES[0], (*RULES[1][:3], 1))):
            with self.assertRaises(ValueError):
                Case(rules, (), False)
        with self.assertRaises(ValueError):
            Case(RULES, (), 0)
        case = Case(RULES, (FIRST,), False)
        for bad in (np.nan, np.inf, -np.inf):
            with self.assertRaises(ValueError):
                infer(case, _training(), lambda a, b: bad)
        for table in (_training()[:-1], _training().astype(float)):
            with self.assertRaises(ValueError):
                infer(case, table, _score)
        with self.assertRaises(ValueError):
            infer(case, _training(), _score, 'other')

    def test_background_excludes_self_and_clamps_spread(self):
        index = {word: i for i, word in enumerate(BACKGROUND)}
        basis = np.eye(len(index))
        similarity = Similarity(lambda w: basis[index.get(w, 0)])
        self.assertEqual(similarity(BACKGROUND[0], BACKGROUND[1]), 0.)
        self.assertEqual(similarity(BACKGROUND[0], BACKGROUND[0]), 50.)
        self.assertEqual(similarity('nudges', BACKGROUND[0]), similarity(BACKGROUND[0], 'nudges'))
        for bad in (np.zeros(2), np.ones((1, 1)), np.array([np.nan])):
            with self.assertRaises(ValueError):
                Similarity(lambda w: bad)
