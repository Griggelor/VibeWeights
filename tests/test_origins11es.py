"""Transitive declarations, unseen dependencies and observation controls."""
from itertools import permutations
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from vibeweights.origins11es import ancestry
from vibeweights.triad11du import parse

with patch.object(sys, 'path', [str(Path(__file__).resolve().parents[1]/'scripts'), *sys.path]):
    import origins11es as lab
    from contacts11es import contacts


class LineageTests(unittest.TestCase):
    def test_inclusive_closure_and_diamond(self):
        graph = {'relay': ('west', 'east'), 'east': ('well',), 'west': ('well',), 'well': ()}
        expected = {'relay': ('east', 'relay', 'well', 'west'), 'west': ('well', 'west')}
        self.assertEqual(ancestry(graph, ('west', 'relay')), expected)
        graph['relay'] = ('east', 'west')
        self.assertEqual(ancestry(dict(reversed(graph.items())), ('relay', 'west')), expected)

    def test_reject_undefined_duplicate_cycle_and_invalid_type(self):
        for graph in ({'s': ('x',)}, {'s': ('x', 'x'), 'x': ()}, {'s': ('s',)},
                      {'s': (), 'a': ('b',), 'b': ('a',)}, {'s': []}, {'s': ('a b',)},
                      {'s': (), 'a b': ()}, {'s': None}):
            with self.subTest(graph=graph), self.assertRaises(ValueError):
                ancestry(graph, ('s',))
        for sources in ((), ('x',), ['s'], ('s', 's')):
            with self.subTest(sources=sources), self.assertRaises(ValueError):
                ancestry({'s': (), 'a': ()}, sources)

    def test_bounded_expansion(self):
        graph = {str(i): (str(i-1),) if i else () for i in range(362)}
        with self.assertRaisesRegex(ValueError, 'excessive ancestry'):
            ancestry(graph, ('361',))

    def test_all_shared_subsets_on_real_gates(self):
        channels = ('first', 'second', 'contact')
        texts = ('report one', 'report two')
        for mask in range(8):
            subset = [s for bit, s in enumerate(channels) if mask & (1 << bit)]
            gate = lab.evidence('case', texts, ('Tom', 'greets', 'Eva'), lab.graph(subset))
            with self.subTest(subset=subset):
                self.assertEqual(gate.pair.accepts(texts), mask not in (3, 7))
                self.assertEqual(gate.accepts(texts), mask in (0, 1, 2, 4))
                self.assertFalse(gate.accepts(texts[::-1]))
                if mask == 7:
                    self.assertEqual(set.intersection(*map(set, gate.ledger.origins.values())),
                                     {'mapping', 'export'})

    def test_omitted_edges_and_renaming(self):
        texts, event = ('first line', 'second line'), ('Tom', 'greets', 'Eva')
        graph = lab.graph(('first', 'backup'), 'backup')
        self.assertFalse(lab.evidence('test', texts, event, graph, 'backup').accepts(texts))
        graph['backup.relay'] = ('backup.local',)
        self.assertTrue(lab.evidence('test', texts, event, graph, 'backup').accepts(texts))

    def test_independent_signal_and_designed_collision(self):
        signals = lab.contacts()
        for i, (a, b, c) in enumerate(permutations(('Nina', 'Paul', 'Zoe'))):
            self.assertEqual(signals[i, 0], ((a, 'salutes', c), (b, 'salutes', c)))
            self.assertEqual(signals[i, 1], ((c, 'comforts', a), (c, 'comforts', b)))

    def test_new_templates_distinct_and_both_sides_changed(self):
        names = ('Nina', 'Paul', 'Zoe')
        previous = {parse(t, names).tokens for t, _, _ in lab.em.inventory('Nina', 'salutes', 'Paul', 'Zoe')}
        for j in (0, 1):
            pairs = dict(lab.forms(*names, j))
            new = pairs.pop('new')
            previous.update(parse(t, names).tokens for t in pairs.pop('em'))
            self.assertTrue(previous.isdisjoint(parse(t, names).tokens for t in new))
            self.assertEqual(len(pairs), 8)
            for label, texts in pairs.items():
                side = int(label[-1])
                self.assertEqual(texts[1-side], new[1-side])
                self.assertNotEqual(texts[side], new[side])
                if label.startswith('multiple'):
                    with self.assertRaisesRegex(ValueError, 'single predicate'):
                        parse(texts[side], names)
                elif 'negation' in label:
                    self.assertTrue(parse(texts[side], names).blocked)

    def test_strict_contact_indices(self):
        import json
        for position, bad in ((0, 0.0), (0, False), (0, -1), (0, 6), (1, True), (1, 1.0), (1, 3)):
            rows = list(contacts())
            rows[0][position] = bad
            with self.subTest(position=position, value=bad), patch.object(
                    lab.subprocess, 'check_output', return_value=json.dumps(rows).encode()):
                with self.assertRaisesRegex(ValueError, 'bad contact index'):
                    lab.contacts()

    def test_reversed_observation_is_not_the_intended_collision(self):
        gold = ('Nina', 'salutes', 'Zoe')
        fault = ('Paul', 'salutes', 'Zoe')
        lab.check_contacts(gold, fault, gold, fault)
        with self.assertRaisesRegex(ArithmeticError, 'matching contact fault'):
            lab.check_contacts(gold, gold[::-1], gold, fault)
        with self.assertRaisesRegex(ArithmeticError, 'schedule drift'):
            lab.check_contacts(fault, fault, gold, fault)

    def test_abstention_alone_does_not_confirm_the_intended_route(self):
        arms = {k: dict(complete=12, intake={'named': 24}) for k in ('new', 'clean')}
        for reason, labels in (
                ('pair', ('all_shared', 'hidden_mapping', 'shared_reports', 'clean_shared')),
                ('graph', ('dangling',)),
                ('observation', ('shared_first_sensor', 'shared_second_sensor', 'renamed_sensor'))):
            for label in labels:
                arms[label] = dict(rejected={reason: 12})
        for label in ('independent_contact', 'miswired_only'):
            arms[label] = dict(abstained=12)
        for side in (0, 1):
            for k, reason in [('relation', 'uncertain'), ('multiple_actions', 'invalid'),
                              ('location_negation', 'operator'), ('action_negation', 'operator')]:
                arms[f'{k}_{side}'] = dict(abstained=12, intake={'named': 12, reason: 12})
        self.assertTrue(lab.local_checks(arms))
        for label in ('relation_0', 'action_negation_1', 'multiple_actions_0', 'location_negation_0'):
            wrong = dict(abstained=12, intake={'operator': 24})
            self.assertFalse(lab.local_checks({**arms, label: wrong}))
        wrong = dict(abstained=12, intake={'named': 12, 'operator': 12})
        self.assertFalse(lab.local_checks({**arms, 'relation_1': wrong}))
