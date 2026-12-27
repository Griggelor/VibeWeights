"""Paired witnesses through the real request and host proposal boundary."""
from dataclasses import replace
import unittest

import numpy as np

from vibeweights.assurance11do import Guarded, Veto
from vibeweights.concord11ds import PairGate
from vibeweights.corroborate11dn import Ledger
from vibeweights.environment import Environment
from vibeweights.event11dh import EventExpert, request
from vibeweights.feedback11dh import Book
from vibeweights.neighbors11dk import Neighbors
from vibeweights.reader11dm import Reader
from vibeweights.roles11dg import RoleReader


WORLD = 'quay'
SOURCES = ('pier', 'deck')
INCIDENT = 'landing'
ROOTS = {'pier': ('east', 'shore'), 'deck': ('ship',), 'other': ('gate',)}
RULES = (('Roy', 'greets', 'Ali', False), ('Ali', 'thanks', 'Roy', True))
TEXTS = ('Roy greets Ali', 'Ali is the person Roy greets')
GOAL = WORLD, 'dh.conclusion'


def signed(texts=TEXTS, *, roots=ROOTS, world=WORLD, values=(True, True)):
    ledger = Ledger(world, roots)
    key = PairGate(ledger, SOURCES, INCIDENT).key(texts)
    for source, value in zip(SOURCES, values):
        ledger = ledger.tell(world, source, key, value, 2)
    return PairGate(ledger, SOURCES, INCIDENT)


class WitnessHost(unittest.TestCase):
    def setUp(self):
        roles = RoleReader.fit([('Kay sees Tom', 'Kay', 'sees', 'Tom'),
                                ('Tom is the person Kay sees', 'Kay', 'sees', 'Tom')])
        observer = Guarded(Reader(roles, Neighbors({'L unused': (1, 0)})), Veto())
        # Only the first directed event is trained. A partial batch could
        # therefore produce exactly the same class as the agreed pair.
        counts = np.zeros((32, 4), dtype='<u4')
        counts[9, 0] = 1
        self.expert = EventExpert('quayReader', WORLD, roles, counts, Book(WORLD, {}),
                                  observer=observer, gate=signed())

    def observe(self, texts, gate):
        expert = replace(self.expert, gate=gate)
        result = Environment([expert], {}).run(request(WORLD, RULES, False, texts), GOAL)
        self.assertFalse(result['faults'])
        self.assertIsNone(result['value'])
        self.assertEqual(len(result['facts']), 1)
        return result['hypotheses']

    def test_only_agreement_yields_a_proposal(self):
        gate = signed()
        self.assertIs(gate.accepts(TEXTS), True)
        self.assertEqual(self.observe(TEXTS, gate), [
            dict(scope=WORLD, topic=GOAL[1], source='quayReader', values=(0,))])
        for texts in (TEXTS[:1], TEXTS + ('Roy greets Ali again',), TEXTS[::-1],
                      (TEXTS[0], TEXTS[0]), ('Roy quietly greets Ali', TEXTS[1]),
                      (TEXTS[0], 'Roy greets Ali today')):
            self.assertEqual(self.observe(texts, gate), [], texts)

    def test_confirmed_texts_still_require_the_same_roles_and_predicate(self):
        for other in ('Ali greets Roy', 'Roy thanks Ali', 'Roy never greets Ali'):
            for texts in ((TEXTS[0], other), (other, TEXTS[0])):
                gate = signed(texts)
                self.assertIs(gate.accepts(texts), True)
                self.assertEqual(self.observe(texts, gate), [], texts)

    def test_same_texts_cannot_reuse_another_binding(self):
        gate = signed()
        key = gate.key(TEXTS)
        for texts in (TEXTS[::-1], ('Roy greets Ali now', TEXTS[1]),
                      (TEXTS[0], 'Roy greets Ali now')):
            self.assertNotEqual(gate.key(texts), key)
            self.assertIs(gate.accepts(texts), False)
        for sources, event in ((SOURCES[::-1], INCIDENT), (('pier', 'other'), INCIDENT),
                               (('other', 'deck'), INCIDENT), (SOURCES, 'departure')):
            altered = PairGate(gate.ledger, sources, event)
            self.assertNotEqual(altered.key(TEXTS), key)
            self.assertIs(altered.accepts(TEXTS), False)
            self.assertEqual(self.observe(TEXTS, altered), [])
        self.assertNotEqual(signed(world='upland').key(TEXTS), key)
        self.assertNotEqual(gate.key(('red', 'blue green')), gate.key(('red blue', 'green')))
        with self.assertRaises(ValueError):
            replace(self.expert, gate=signed(world='upland'))
        with self.assertRaises(ValueError):
            PairGate(gate.ledger, ('pier', 'pier'), INCIDENT)
        for invalid in (TEXTS[:1], TEXTS * 2, list(TEXTS), (TEXTS[0], TEXTS[0]),
                        (TEXTS[0], ' roy  greets ALI ')):
            self.assertIs(gate.accepts(invalid), False)
            with self.assertRaises(ValueError):
                gate.key(invalid)

    def test_disjoint_named_witnesses_must_both_affirm(self):
        overlap = dict(ROOTS, deck=('ship', 'shore'))
        for gate in (signed(roots=overlap), signed(values=(False, False)),
                     signed(values=(True, False)), signed(values=(False, True))):
            self.assertIs(gate.accepts(TEXTS), False)
            self.assertEqual(self.observe(TEXTS, gate), [])

    def test_unrelated_vote_cannot_hide_overlap_or_dissent(self):
        for gate, vote in ((signed(roots=dict(ROOTS, deck=('shore',))), True),
                           (signed(), False)):
            key = gate.key(TEXTS)
            updated = gate.ledger.tell(WORLD, 'other', key, vote, 1)
            self.assertIs(updated.resolve(key), True if vote else None)
            challenged = PairGate(updated, SOURCES, INCIDENT)
            self.assertIs(challenged.accepts(TEXTS), False)
            self.assertEqual(self.observe(TEXTS, challenged), [])

    def test_bystander_cannot_replace_withdrawn_witness(self):
        gate = signed()
        key = gate.key(TEXTS)
        for source in SOURCES:
            ledger = gate.ledger.withdraw(WORLD, source, key, 5)
            ledger = ledger.tell(WORLD, 'other', key, True, 1)
            self.assertIs(ledger.resolve(key), True)
            withdrawn = PairGate(ledger, SOURCES, INCIDENT)
            self.assertIs(withdrawn.accepts(TEXTS), False)
            self.assertEqual(self.observe(TEXTS, withdrawn), [])
            for stale in (4, 5):
                with self.assertRaises(ValueError):
                    ledger.tell(WORLD, source, key, True, stale)
            renewed = ledger.tell(WORLD, source, key, True, 6)
            self.assertIs(PairGate(renewed, SOURCES, INCIDENT).accepts(TEXTS), True)
            self.assertIs(withdrawn.accepts(TEXTS), False)
