"""Independent checks for DW query construction, scoring and the live gate."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np

from vibeweights.assurance11do import Guarded, Veto
from vibeweights.neighbors11dk import Neighbors
from vibeweights.reader11dm import Reader
from vibeweights.roles11dg import RoleReader
from vibeweights.triad11du import Bound, Head

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import paired11dw as dw


NAMES = ('Nina', 'Paul', 'Zoe')


def fixed(reverse=False):
    # A hand-specified order rule, no access to the saved models or lessons.
    roles = RoleReader((0, 0, 0), frozenset('s'), frozenset())
    parent = Guarded(Reader(roles, Neighbors({'L unused': (1, 0)})), Veto())
    values = ((2., 0., 0.), (0., 2., 0.), (0., 0., 2.))
    order = (1, 0, 2) if reverse else (0, 1, 2)
    weights = tuple((f'index {i}', *values[j]) for i, j in enumerate(order))
    return Bound(parent, Head(weights, .1, False), frozenset(NAMES))


class PairedDWTest(unittest.TestCase):
    def setUp(self):
        self.row = dw.Trial(0, ('Nina salutes Paul by Zoe', 'Nina salutes Paul near Zoe'),
                            ('Nina', 'salutes', 'Paul'), 'Zoe')
        self.packet = dw.gates(self.row.texts, 'test')
        self.counts = np.zeros((32, 4), dtype='<u4')
        self.counts[8, 2] = self.counts[9, 0] = 1

    def test_inventory_and_query_scope(self):
        rows = dw.inventory(NAMES)
        self.assertEqual(len(rows), 864)
        self.assertEqual([row.form for row in rows[:12]], list(range(12)))
        self.assertEqual({row.event[1] for row in rows[:12]}, {'salutes'})
        for row in rows:
            a, v, b = row.event
            pairs = set()
            for i, (signal,) in enumerate(row.questions()):
                payload = json.loads(bytes(signal.values))
                self.assertEqual(payload['texts'], list(row.texts))
                self.assertFalse(payload['negative'])
                first, other = payload['rules']
                self.assertEqual(first[1::2], [v, False])
                self.assertEqual(other, [first[0], 'helps', first[2], True])
                if i == 0:
                    self.assertEqual(first[::2], [a, b])
                pairs.add(frozenset(first[::2]))
            self.assertEqual(pairs, {frozenset(NAMES)-{n} for n in NAMES})

    def test_any_outside_proposal_is_an_error(self):
        cases = [(0, None, None), (None, 2, 3), (2, 0, 1)]
        stats = dw.tally(cases)
        self.assertEqual(stats['false_pair'], 4)
        self.assertEqual(stats['errors'], 5)
        self.assertEqual(stats['complete'], 1)
        self.assertEqual(stats['missed'], 1)

    def test_physical_controls(self):
        yes, no = (0, None, None), (None,)*3
        expected = dict(shared=no, removed=no, restored=yes, other=no, reversed=no,
                        different_verb=no, extra_action=no, common_false=(None, 0, None))
        seen = set()
        for key, row, gate in dw.controls(self.row, 'test', self.packet):
            self.assertEqual(gate.accepts(row.texts), key not in ('shared', 'removed', 'other'))
            actual = dw.votes(fixed(), fixed(), self.counts, row.texts, gate, row.questions())
            self.assertEqual(actual, expected[key], key)
            dw.check_control(key, actual, yes)
            seen.add(key)
            if key == 'reversed':
                # A misread of the altered account can agree with the first.
                mistaken = dw.votes(fixed(), fixed(True), self.counts, row.texts,
                                    gate, row.questions())
                self.assertEqual(mistaken, yes)
                dw.check_control(key, mistaken, yes)
        self.assertEqual(seen, set(expected))
        with self.assertRaises(ArithmeticError):
            dw.check_control('shared', (None, None, 2), yes)
        with self.assertRaises(ArithmeticError):
            dw.check_control('restored', no, yes)

    def test_fixed_readers_through_environment(self):
        models = {'context': fixed(), 'position': fixed(True)}
        report = dw.run(models, self.counts, [self.row])
        self.assertEqual(report['invocations'], 4*3*9)
        self.assertEqual(report['published'], 0)
        arms = report['arms']
        self.assertEqual(arms['context/context']['complete'], 1)
        self.assertEqual(arms['position/position']['wrong_direction_or_class'], 1)
        self.assertEqual(arms['context/context']['controls']['common_false']['false_confirmations'], 1)
        for key in ('context/position', 'position/context'):
            self.assertEqual(arms[key]['missed'], 1)
            self.assertEqual(arms[key]['agreement']['disagree'], 1)
            self.assertEqual(arms[key]['controls']['reversed']['active'], 1)
