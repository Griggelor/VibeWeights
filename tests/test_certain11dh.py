"""Brute-force all small readings and compare against compact support propagation."""
from itertools import product
import unittest

import numpy as np

from vibeweights.certain11dh import decide, possibilities
from vibeweights.feedback11dh import Book
from vibeweights.open11df import Case


RULES = (('Al', 'calls', 'Bo', False), ('Bo', 'helps', 'Al', True))
FIRST = ('Al', 'phones', 'Bo')
SECOND = ('Bo', 'aids', 'Al')
KEY = ('calls', 'phones')


def _enumerate(case, table, evidence):
    """No state merging. Construct literal events and evaluate each complete assignment."""
    observed = sorted({f[1] for f in case.facts})
    meanings = [r[1] for r in case.rules]
    out = set()
    for assignment in product([None] + meanings, repeat=len(observed)):
        mapping = dict(zip(observed, assignment))
        if any(mapping[v] != v for v in set(observed) & set(meanings)):
            continue
        if any((mapping[w] == rule) != verdict for (rule, w), verdict in evidence.items()
               if rule in meanings and w in mapping):
            continue
        facts = {(a, mapping[v], b) for a, v, b in case.facts}
        a, b = case.rules
        row = int(''.join('1' if bit else '0' for bit in
                          (case.negative, b[3], a[3], b[:3] in facts, a[:3] in facts)), 2)
        active = [k for k, count in enumerate(table[row]) if count]
        out.add(active[0] if len(active) == 1 else None)
    return frozenset(out)


def _table():
    # Deliberately give the no-rule world class zero. Never infer class meaning from its id.
    return np.tile(np.eye(4, dtype='<u4'), (8, 1))


class Certainty(unittest.TestCase):
    def test_all_partial_answers_against_explicit_assignments(self):
        facts = (FIRST, SECOND, FIRST[::-1], ('Al', 'sees', 'Bo'), FIRST)
        keys = list(product(('calls', 'helps'), ('phones', 'aids', 'sees')))
        table = _table()
        table[4:8] = table[4:8, ::-1]
        table[24] = 0
        table[25, 2] = 9
        table[20:24] = np.roll(table[20:24], 1, axis=1)
        for reverse, query in product((False, True), repeat=2):
            case = Case(RULES[::-1] if reverse else RULES, facts, query)
            for verdicts in product((True, False, None), repeat=6):
                evidence = {k: v for k, v in zip(keys, verdicts) if v is not None}
                expected = _enumerate(case, table, evidence)
                actual = possibilities(case, table, evidence)
                self.assertIs(type(actual), frozenset)
                self.assertEqual(actual, expected, (case, evidence))
                choice = decide(case, table, evidence)
                self.assertEqual(choice, next(iter(expected)) if len(expected) == 1 else None)
                if choice is not None:
                    self.assertIs(type(choice), int)

    def test_repetition_is_one_meaning_and_rivals_can_be_inconsistent(self):
        case = Case(RULES, (FIRST, FIRST[::-1])*32, False)
        table = _table()
        self.assertEqual(possibilities(case, table, {}), {0, 1, 2})
        self.assertEqual(possibilities(case, table, {KEY: False}), {0, 2})
        self.assertEqual(decide(case, table, {KEY: True}), 1)
        rival = ('helps', 'phones')
        self.assertEqual(decide(case, table, {KEY: False, rival: False}), 0)
        contradiction = {KEY: True, rival: True}
        self.assertEqual(possibilities(case, table, contradiction), frozenset())
        self.assertIsNone(decide(case, table, contradiction))

    def test_direction_irrelevant_pairs_literal_binding_and_late_conflict(self):
        table = _table()
        case = Case(RULES, (FIRST,), False)
        irrelevant = {KEY[::-1]: True, ('calls', 'runs'): True, ('helps', 'runs'): True}
        self.assertEqual(possibilities(case, table, irrelevant), {0, 1})
        self.assertEqual(decide(case, table, irrelevant | {KEY: False}), 0)
        reversed_roles = Case(RULES, (FIRST[::-1],), False)
        self.assertEqual(decide(reversed_roles, table, {KEY: True}), 0)
        literal = Case(RULES, (RULES[0][:3], RULES[1][:3], FIRST), False)
        self.assertEqual(decide(literal, table, {}), 3)
        for conflict in ({('helps', 'calls'): True}, {KEY: True, ('helps', 'phones'): True}):
            self.assertEqual(possibilities(literal, table, conflict), frozenset())

    def test_missing_ambiguous_and_converging_table_rows(self):
        table = _table()
        case = Case(RULES, (FIRST,), False)
        table[9] = 0
        self.assertEqual(possibilities(case, table, {}), {0, None})
        self.assertIsNone(decide(case, table, {}))
        self.assertEqual(possibilities(case, table, {KEY: True}), {None})
        table[9] = [99, 1, 0, 0]
        self.assertIsNone(decide(case, table, {}))
        table[9, 1] = 0
        self.assertEqual(decide(case, table, {}), 0)
        self.assertEqual(decide(Case(RULES, (), False), table, {}), 0)

    def test_sixty_four_distinct_verbs_preserve_even_the_all_null_world(self):
        facts = tuple(('Al', 'v' + chr(97+i//26) + chr(97+i%26), 'Bo') for i in range(64))
        case = Case(RULES, facts, False)
        self.assertEqual(possibilities(case, _table(), {}), {0, 1})
        exclusions = {('calls', v): False for a, v, b in facts}
        self.assertEqual(decide(case, _table(), exclusions), 0)
        exclusions.pop(('calls', facts[-1][1]))
        self.assertIsNone(decide(case, _table(), exclusions))

    def test_book_withdrawal_reopens_the_answer(self):
        case = Case(RULES, (FIRST,), False)
        root = Book('world', {'a': 'source', 'b': 'second'})
        active = root.tell('world', 'a', KEY, False).tell('world', 'b', KEY, False)
        self.assertEqual(decide(case, _table(), {KEY: active.resolve(KEY)}), 0)
        removed = active.withdraw('world', 'a', KEY)
        self.assertIsNone(removed.resolve(KEY))
        self.assertIsNone(decide(case, _table(), {}))

    def test_invalid_inputs(self):
        case = Case(RULES, (FIRST,), False)
        for bad in (None, [], {KEY: 0}, {KEY: None}, {KEY: np.bool_(True)},
                    {'calls': True}, {('calls', 'BAD'): True}):
            with self.assertRaises(ValueError):
                possibilities(case, _table(), bad)
        for bad in (_table()[:-1], _table().astype(float), None):
            with self.assertRaises(ValueError):
                decide(case, bad, {})
        with self.assertRaises(ValueError):
            decide(None, _table(), {})
