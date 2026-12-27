"""Integration challenges for the optional observation path and host boundary."""
import unittest
from unittest.mock import Mock, patch

import numpy as np

from vibeweights import certain11dh
from vibeweights.assurance11do import Guarded, Veto
from vibeweights.environment import Environment, Limits, Signal
from vibeweights.event11dh import EventExpert, request
from vibeweights.feedback11dh import Book
from vibeweights.neighbors11dk import Neighbors
from vibeweights.reader11dm import Reader
from vibeweights.roles11dg import RoleReader


WORLD = 'lab.port'
GOAL = WORLD, 'dh.conclusion'
RULES = (('Zoe', 'greets', 'Ian', True), ('Ian', 'thanks', 'Zoe', False))
DIRECT = 'Ian thanks Zoe'
CONTEXT = 'Zoe greets Ian near the boats'
BLOCKED = 'Zoe greets Ian and a child'


def ask(*texts):
    return request(WORLD, RULES, False, texts)


class Host(unittest.TestCase):
    def setUp(self):
        roles = RoleReader.fit([('Tom knows Sue', 'Tom', 'knows', 'Sue')])
        self.local = Neighbors.fit(roles, [
            ('Tom sees Sue near the shops', ('Sue', 'Tom'), 'sees')])
        self.veto = Veto(frozenset({'and'}))
        self.observer = Guarded(Reader(roles, self.local), self.veto)
        # Each matching directed event sets its own bit in the result.
        counts = np.zeros((32, 4), dtype='<u4')
        counts[4:8] = np.eye(4, dtype='<u4')
        self.args = ('port', WORLD, roles, counts, Book(WORLD, {}))
        self.old = EventExpert(*self.args)
        self.new = EventExpert(*self.args, observer=self.observer)

    def test_incompatible_observers(self):
        reversed_roles = RoleReader.fit([('Tom knows Sue', 'Sue', 'knows', 'Tom')])
        for bad in (object(), False, Reader(self.args[2], self.local),
                    Guarded(Reader(reversed_roles, self.local), self.veto)):
            with self.assertRaises(ValueError):
                EventExpert(*self.args, observer=bad)

    def test_mixed_readings_and_standard_path(self):
        with patch.object(Guarded, 'discover', autospec=True, side_effect=Guarded.discover) as spy:
            self.assertEqual(self.old.forward(ask(DIRECT)), (Signal(*GOAL, (2,)),))
            self.assertEqual(self.old.forward(ask(CONTEXT, DIRECT)), ())
            self.assertEqual(self.old.forward(ask(BLOCKED)), (Signal(*GOAL, (1,)),))
            spy.assert_not_called()
            self.assertEqual(self.new.forward(ask(CONTEXT, DIRECT)), (Signal(*GOAL, (3,)),))
            self.assertEqual([call.args[1:] for call in spy.call_args_list],
                             [(CONTEXT, ('Ian', 'Zoe')), (DIRECT, ('Ian', 'Zoe'))])
        self.assertEqual(self.new.forward(ask(DIRECT, CONTEXT)), (Signal(*GOAL, (3,)),))
        self.assertEqual(self.new.forward(ask('Ian greets Zoe near the boats')),
                         (Signal(*GOAL, (0,)),))

    def test_word_callback_only_when_needed_and_permitted(self):
        # No local evidence for either candidate. The callback has no role labels.
        choice = Mock(return_value='greets')
        local = Neighbors({'L unused': (1, 0)})
        guarded = Guarded(Reader(self.args[2], local, choice=choice), self.veto)
        expert = EventExpert(*self.args, observer=guarded)
        self.assertEqual(expert.forward(ask(DIRECT)), (Signal(*GOAL, (2,)),))
        self.assertEqual(expert.forward(ask(BLOCKED)), ())
        self.assertEqual(expert.forward(request('away', RULES, False, (CONTEXT,))), ())
        choice.assert_not_called()
        self.assertEqual(expert.forward(ask(CONTEXT)), (Signal(*GOAL, (1,)),))
        choice.assert_called_once_with('greets', 'boats')
        choice.return_value = None
        self.assertEqual(expert.forward(ask(CONTEXT)), ())

    def test_abstention_blocks_entire_batch(self):
        for texts in ((BLOCKED,), (BLOCKED, DIRECT), (CONTEXT, DIRECT, BLOCKED),
                      (DIRECT, 'Zoe never greets Ian'), (DIRECT, 'Zoe greets Mia')):
            with self.subTest(texts=texts), patch.object(certain11dh, 'decide') as decide:
                result = Environment([self.new], {}).run(ask(*texts), GOAL)
                self.assertFalse(result['faults'] or result['hypotheses'])
                self.assertIsNone(result['value'])
                decide.assert_not_called()

    def test_no_access_on_probe_or_retagged_request(self):
        foreign = request('lab.other', RULES, False, (CONTEXT,))
        forged = (Signal(WORLD, 'dh.request', foreign[0].values),)
        with patch.object(Guarded, 'discover', side_effect=AssertionError) as spy:
            for incoming in (foreign, forged):
                result = Environment([self.new], {}).run(incoming, GOAL, limits=Limits(probes=1))
                self.assertEqual(result['probes'], 1)
                self.assertFalse(result['faults'] or result['hypotheses'])
                self.assertIsNone(result['value'])
            spy.assert_not_called()

    def test_observer_has_no_publication_rights(self):
        for validators in ({}, {GOAL: lambda *_: False}):
            result = Environment([self.new], validators).run(ask(CONTEXT), GOAL)
            self.assertFalse(result['faults'])
            self.assertEqual(result['hypotheses'], [
                dict(source='port', scope=WORLD, topic=GOAL[1], values=(1,))])
            self.assertIsNone(result['value'])
            self.assertEqual(len(result['facts']), 1)
