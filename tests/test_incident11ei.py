"""Fresh attribution, independent observations and two controlled alias reports."""
from dataclasses import replace
from unittest import TestCase

from vibeweights.assurance11do import Guarded, Veto
from vibeweights.attribute11ea import Open
from vibeweights.concord11ds import PairGate
from vibeweights.corroborate11dn import Ledger
from vibeweights.incident11ei import combine, incident
from vibeweights.intake11ec import Intake
from vibeweights.neighbors11dk import Neighbors
from vibeweights.observe11ee import ObservationGate, Observations
from vibeweights.reader11dm import Reader
from vibeweights.reference11dz import Extension
from vibeweights.roles11dg import RoleReader
from vibeweights.select11eb import Gate, Selector
from vibeweights.triad11du import Bound, Duet, Head
from vibeweights.world11eh import Router, School


TEXTS = ('With Emil as the cook and Lara as the pilot Omar greets the chef',
         'With Lara as the pilot and Emil as the cook Omar greets the guide')
EVENT = ('Omar', 'greets', 'Emil')
NAMES = ('Emil', 'Omar')


def signed(key, texts=TEXTS, scope='lab', event=EVENT):
    ledger = Ledger(scope, {'north': ('a',), 'south': ('b',), 'eye': ('c',)})
    pair = PairGate(ledger, ('north', 'south'), key)
    for source in pair.sources:
        ledger = ledger.tell(scope, source, pair.key(texts), True, 1)
    stream = Observations(scope, 'eye', ('c',)).record(scope, key, 1, event)
    return ObservationGate(replace(pair, ledger=ledger), stream, 'eye')


class IncidentTest(TestCase):
    def setUp(self):
        router = Router.fit([('moss pine', 'hill'), ('moss tree', 'hill'),
                             ('foam wave', 'sea'), ('foam water', 'sea')])
        self.book = School('lab', router, ('cook', 'pilot'), ('chef', 'guide'), ('tutor',))
        for cue in self.book.cues:
            for world, term in (('hill', 'cook'), ('sea', 'pilot')):
                self.book = self.book.record('lab', world, 'tutor', cue, 1, term)
        self.key = incident(self.book, 'lab', 'r1', 'moss')
        self.gate = signed(self.key)
        h = Head((('index 0', 1., 0., 0.), ('index 1', 0., 1., 0.)), .25, True)
        roles = Head((('direct post near True', 1., 0., 0.),
                      ('direct post near single', 0., 1., 0.),
                      ('direct pre near True', 0., 1., 0.),
                      ('direct pre near single', 1., 0., 0.)), .25, True)
        ext = Extension(h, roles, (('former', 'latter', 'ordinal'),), 'linked')
        model = Selector(Open(ext, parallel=True), Gate((('bias', 1.),)))
        reader = Reader(RoleReader.fit([('Kay sees Tom', 'Kay', 'sees', 'Tom')]),
                        Neighbors({'L unused': (1, 0)}))
        self.base = Bound(Guarded(reader, Veto()), model, frozenset(('Emil', 'Lara', 'Omar')),
                          frozenset(('teacher',)))

    def build(self, **kw):
        args = dict(base=self.base, book=self.book, reference='r1', context='moss',
                    texts=TEXTS, gate=self.gate)
        args.update(kw)
        return combine(**args)

    def test_exact_context_and_snapshot_even_when_meaning_is_identical(self):
        newer = self.book.record('lab', 'sea', 'tutor', 'chef', 2, 'pilot')
        self.assertEqual(self.key, incident(replace(self.book), 'lab', 'r1', 'moss'))
        for change in (dict(book=newer), dict(reference='r2'), dict(context='moss tree'),
                       dict(context='foam'), dict(context='moss moss')):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.build(**change)
        for context in ('', None, 'pine', 'ash', 'foam moss', 'not moss', True):
            with self.assertRaises(ValueError):
                incident(self.book, 'lab', 'r1', context)
        for scope, ref in (('other', 'r1'), ('lab', 'bad ref'), ('lab', 1), ('lab', '')):
            with self.assertRaises(ValueError):
                incident(self.book, scope, ref, 'moss')
        with self.assertRaises(ValueError):
            self.build(gate=signed(self.key, scope='other'))

    def test_checked_intakes_and_exact_packet(self):
        duet = self.build()
        self.assertIs(type(duet), Duet)
        self.assertIs(duet.bound_gate, self.gate)
        for side in (duet.left, duet.right):
            self.assertIs(type(side), Intake)
            self.assertEqual(side.bound.occupations, frozenset(('cook', 'pilot')))
            self.assertIs(side.bound.registry, self.base.registry)
            self.assertIs(side.reader, self.base.reader)
        self.assertEqual(self.base.occupations, frozenset(('teacher',)))
        for text in TEXTS:
            self.assertEqual(duet.discover(text, NAMES), EVENT)
            self.assertIsNone(duet.discover(text, ('Lara', 'Omar')))
            self.assertIsNone(duet.discover(text+' ', NAMES))
        sea = incident(self.book, 'lab', 'r1', 'foam')
        other = ('Omar', 'greets', 'Lara')
        duet = self.build(context='foam', gate=signed(sea, event=other))
        for text in TEXTS:
            self.assertEqual(duet.discover(text, ('Lara', 'Omar')), other)
        with self.assertRaises(ValueError):
            replace(duet, left=object())

    def test_revocation_disagreement_and_replay(self):
        g = self.gate
        for bad in (TEXTS[::-1], (TEXTS[0], TEXTS[1]+' '), list(TEXTS), TEXTS[:1]):
            with self.assertRaises(ValueError):
                self.build(texts=bad)
        ledger = g.ledger.tell('lab', 'north', g.pair.key(TEXTS), False, 2)
        for bad in (g.pair, None, replace(g, pair=replace(g.pair, ledger=ledger)),
                    replace(g, observations=g.observations.record('lab', self.key, 2, None)),
                    replace(g, observations=replace(g.observations, roots=('a',)))):
            with self.assertRaises(ValueError):
                self.build(gate=bad)
        contrary = signed(self.key, event=EVENT[::-1])
        duet = self.build(gate=contrary)
        self.assertFalse(contrary.supports(duet.discover(TEXTS[0], NAMES)))

    def test_registered_names_negation_and_ambiguous_introductions(self):
        for text in (TEXTS[0].replace('Lara', 'Ivo'), TEXTS[0].replace('With', 'Unknown'),
                     TEXTS[0].replace('Omar', 'not Omar'), TEXTS[0].replace('With', 'Without')):
            pair = (text, TEXTS[1])
            duet = self.build(texts=pair, gate=signed(self.key, pair))
            self.assertIsNone(duet.discover(text, NAMES))
            self.assertEqual(duet.discover(pair[1], NAMES), EVENT)

    def test_installed_expert_requires_original_gate_instance(self):
        import numpy as np
        from vibeweights.event11dh import EventExpert
        from vibeweights.feedback11dh import Book

        duet = self.build()
        expert = EventExpert('test', 'lab', self.base.reader.roles, np.zeros((32, 4), '<u4'),
                             Book('lab', {'one': 'first', 'two': 'second'}), duet, self.gate)
        other = signed(incident(self.book, 'lab', 'r2', 'moss'))
        clone = replace(self.gate)
        self.assertEqual(clone, self.gate)
        self.assertIsNot(clone, self.gate)
        for label, gate in (('new incident', other), ('equal copy', clone), ('pair only', self.gate.pair)):
            self.assertTrue(gate.accepts(TEXTS))
            with self.subTest(case=label), self.assertRaises(ValueError):
                replace(expert, gate=gate)
        rebuilt = self.build(reference='r2', gate=other)
        self.assertIs(replace(expert, gate=other, observer=rebuilt).gate, other)
        legacy = Duet(self.base, self.base, TEXTS)
        self.assertIs(replace(expert, gate=self.gate.pair, observer=legacy).observer, legacy)

    def test_intake_pair_cannot_drop_binding_or_mix_reader_types(self):
        duet = self.build()
        for readers in ((duet.left, duet.right), (self.base, duet.right), (duet.left, self.base)):
            with self.subTest(left=type(readers[0]), right=type(readers[1])), self.assertRaises(ValueError):
                Duet(*readers, TEXTS)
        with self.assertRaises(ValueError):
            replace(duet, texts=TEXTS[::-1])
