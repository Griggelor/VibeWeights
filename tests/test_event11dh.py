"""DH3 integration via real environment rounds. Only external fixtures validate."""
import json
import unittest
from unittest.mock import patch

import numpy as np

from vibeweights import certain11dh
from vibeweights.environment import Environment, Limits, Signal
from vibeweights.event11dh import EventExpert, request
from vibeweights.feedback11dh import Book
from vibeweights.roles11dg import RoleReader


WORLD = 'lab.one'
GOAL = (WORLD, 'dh.conclusion')
RULES = (('Kim', 'helps', 'Ada', False), ('Ada', 'calls', 'Kim', True))
OBS = ('Kim aids Ada',)
PAIR = ('helps', 'aids')


def confirmed(book, pair, verdict):
    return book.tell(WORLD, 'a', pair, verdict).tell(WORLD, 'b', pair, verdict)


class Events(unittest.TestCase):
    def setUp(self):
        self.reader = RoleReader.fit([('Jo meets Eve', 'Jo', 'meets', 'Eve'),
                                      ('Eve is someone Jo knows', 'Jo', 'knows', 'Eve')])
        self.base = Book(WORLD, {'a': 'first', 'b': 'second', 'c': 'third'})
        self.known = confirmed(self.base, PAIR, True)
        # Controlled table. Positive only -> class zero, negative only -> one.
        self.counts = np.zeros((32, 4), dtype='<u4')
        self.counts[[8, 9, 10, 11, 24, 25, 26, 27], [2, 0, 1, 3, 2, 1, 0, 3]] = 1

    def expert(self, book):
        return EventExpert('reader', WORLD, self.reader, self.counts, book)

    def test_external_validation_and_frozen_head(self):
        inputs = request(WORLD, RULES, False, OBS)
        expert = self.expert(self.known)
        self.counts[:] = 0
        for validators in ({}, {GOAL: lambda snapshot, value: False}):
            result = Environment([expert], validators).run(inputs, GOAL)
            self.assertFalse(result['faults'])
            self.assertEqual(result['status'], 'STAGNATION')
            self.assertIsNone(result['value'])
            self.assertEqual(result['hypotheses'], [
                dict(scope=WORLD, topic=GOAL[1], source='reader', values=(0,))])
            self.assertEqual(len(result['facts']), 1)
        env = Environment([expert], {GOAL: lambda snapshot, value: value == (0,)})
        self.assertEqual(env.run(inputs, GOAL)['value'], [0])
        self.assertIsNone(Environment([], {}).run(inputs, GOAL)['value'])

    def test_unordered_names_negation_and_multiple_sentences(self):
        expert = self.expert(self.known)
        for texts, negative, expected in (
                (('Ada is someone Kim aids',), True, 1),
                (('Kim helps Ada', 'Ada calls Kim'), False, 3),
                (('Kim calls Ada', 'Ada helps Kim'), False, 2),
                (('Kim aids Ada', 'Kim aids Ada', 'Kim calls Ada'), False, 0)):
            inputs = request(WORLD, RULES, negative, texts)
            env = Environment([expert], {GOAL: lambda snapshot, value: value == (expected,)})
            result = env.run(inputs, GOAL)
            self.assertFalse(result['faults'])
            self.assertEqual(result['value'], [expected])
            self.assertEqual(result['steps'], 1)

    def test_discovery_and_resolved_testimony_only(self):
        other = ('calls', 'aids')
        book = confirmed(self.base, other, False).tell(WORLD, 'a', PAIR, True)
        expert = self.expert(book)
        with patch.object(certain11dh, 'decide', wraps=certain11dh.decide) as decide:
            self.assertEqual(expert.forward(request(WORLD, RULES, False, OBS)), ())
            case, _, evidence = decide.call_args.args
            self.assertEqual(case.facts, (('Kim', 'aids', 'Ada'),))
            self.assertEqual(evidence, {other: False})
        # A resolved negative is informative even without a positive mapping.
        rejected = confirmed(self.base, PAIR, False)
        result = self.expert(rejected).forward(request(WORLD, RULES, False, OBS))
        self.assertEqual(result, (Signal(*GOAL, (2,)),))
        for unresolved in (self.base, self.known.withdraw(WORLD, 'a', PAIR),
                           self.known.tell(WORLD, 'c', PAIR, False),
                           confirmed(self.base, PAIR[::-1], True),
                           confirmed(self.known, other, True)):
            self.assertEqual(self.expert(unresolved).forward(request(WORLD, RULES, False, OBS)), ())

    def test_unreadable_observation_vetoes_even_decisive_facts(self):
        for bad in ('Ada helps and calls Kim', 'Ada knows Jo', 'Ada Kim', 'Kim aids Ada Ada'):
            inputs = request(WORLD, RULES, False, ('Kim helps Ada', 'Ada calls Kim', bad))
            with patch.object(certain11dh, 'decide', side_effect=AssertionError):
                self.assertEqual(self.expert(self.known).forward(inputs), ())

    def test_out_of_domain_polarity_and_conditionals(self):
        expert = self.expert(self.known)
        env = Environment([expert], {GOAL: lambda *_: True})
        for text in ('Kim never helps Ada', 'Kim hardly ever helps Ada', 'If Kim helps Ada',
                     'Kim no longer helps Ada', 'Kim does not help Ada', 'Unless Kim helps Ada',
                     'Perhaps Kim helps Ada', 'Kim rarely helps Ada', 'Suppose Kim helps Ada'):
            with self.subTest(text=text):
                result = env.run(request(WORLD, RULES, False, (text,)), GOAL)
                self.assertFalse(result['faults'] or result['hypotheses'])
                self.assertIsNone(result['value'])
        # A modal spelling can also be the name of a person.
        rules = (('Will', 'helps', 'May', False), ('May', 'calls', 'Will', True))
        question = request(WORLD, rules, False, ('Will helps May',))
        self.assertEqual(env.run(question, GOAL)['value'], [0])

    def test_foreign_world_even_when_probed(self):
        with self.assertRaises(ValueError):
            self.expert(Book('elsewhere', {}))
        expert = self.expert(self.known)
        incoming = request('elsewhere', RULES, False, OBS)
        retagged = Signal(WORLD, 'dh.request', incoming[0].values)
        env = Environment([expert], {GOAL: lambda *_: True})
        for signals in (incoming, (retagged,), (Signal(WORLD, 'other', (1,)),)):
            with patch.object(RoleReader, 'discover', side_effect=AssertionError):
                result = env.run(signals, GOAL, limits=Limits(probes=1))
            self.assertEqual(result['probes'], 1)
            self.assertFalse(result['faults'] or result['hypotheses'])

    def test_bad_signal_and_injected_label(self):
        expert = self.expert(self.known)
        original = request(WORLD, RULES, False, OBS)[0]
        data = json.loads(bytes(original.values))
        bad = [(255,), (1.5,), (123,), (32,) + original.values,
               (float(original.values[0]),) + original.values[1:]]
        for edits in (dict(gold=0), dict(negative=0), dict(texts=[]), dict(rules=[[]]),
                      dict(texts=['Kim aids Ada']*4), dict(texts=['Kim  aids Ada'])):
            bad.append(tuple(json.dumps(dict(data, **edits), sort_keys=True, separators=(',', ':')).encode()))
        for values in bad:
            inputs = (Signal(WORLD, original.topic, values),)
            self.assertFalse(expert.relevant(inputs))
            self.assertEqual(expert.forward(inputs), ())
        for texts in ((), OBS*4, ('Kim aids Ada!',)):
            with self.assertRaises(ValueError):
                request(WORLD, RULES, False, texts)


if __name__ == '__main__':
    unittest.main()
