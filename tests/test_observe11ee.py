"""Directed observations against withdrawals, replays and source aliasing."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from vibeweights.assurance11do import Guarded, Veto
from vibeweights.concord11ds import PairGate
from vibeweights.corroborate11dn import Ledger
from vibeweights.environment import Environment
from vibeweights.event11dh import EventExpert, request
from vibeweights.feedback11dh import Book
from vibeweights.neighbors11dk import Neighbors
from vibeweights.observe11ee import ObservationGate, Observations
from vibeweights.reader11dm import Reader
from vibeweights.roles11dg import RoleReader
from vibeweights.triad11du import Bound, Duet, Head, parse


TEXTS = ('Roy greets Ali near Tom', 'Roy greets Ali while Tom is away')
EVENT = ('Roy', 'greets', 'Ali')
WORLD = 'quay'
KEY = 'arrival'
RULES = ((*EVENT, False), ('Ali', 'thanks', 'Roy', True))


def signed():
    sources = ('port', 'boat')
    ledger = Ledger(WORLD, {'port': ('a', 'b'), 'boat': ('c', 'd'), 'eye': ('e', 'f')})
    key = PairGate(ledger, sources, KEY).key(TEXTS)
    for source in sources:
        ledger = ledger.tell(WORLD, source, key, True, 1)
    return PairGate(ledger, sources, KEY)


class ObservationTest(TestCase):
    def setUp(self):
        self.base = Observations(WORLD, 'eye', ('e', 'f'))
        self.seen = self.base.record(WORLD, KEY, 1, EVENT)
        self.gate = ObservationGate(signed(), self.seen, 'eye')

    def test_identity_roots_scope_and_incident(self):
        self.assertIs(self.gate.ledger, self.gate.pair.ledger)
        self.assertTrue(self.gate.accepts(TEXTS))
        self.assertFalse(self.gate.accepts(TEXTS[::-1]))
        self.assertFalse(replace(self.gate, observations=self.base).accepts(TEXTS))
        self.assertFalse(replace(self.gate, observations=replace(self.seen, roots=('x',))).accepts(TEXTS))
        for source, roots in [('port', ('x',)), ('boat', ('y',)),
                              ('foreign', ('x', 'b')), ('foreign', ('d', 'y'))]:
            stream = replace(self.seen, source=source, roots=roots)
            gate = ObservationGate(self.gate.pair, stream, source)
            self.assertFalse(gate.accepts(TEXTS))
            self.assertFalse(gate.supports(EVENT))
        for bad in (replace(self.seen, scope='lake'), replace(self.seen, source='boat')):
            with self.assertRaises(ValueError):
                replace(self.gate, observations=bad)
        with self.assertRaises(ValueError):
            self.base.record('lake', KEY, 1, EVENT)
        other = self.base.record(WORLD, 'departure', 1, EVENT)
        self.assertFalse(replace(self.gate, observations=other).accepts(TEXTS))

    def test_revisions_are_per_incident_and_survive_restart(self):
        corrected = self.seen.record(WORLD, KEY, 7, EVENT[::-1])
        later = corrected.record(WORLD, 'other', 100, EVENT)
        self.assertFalse(replace(self.gate, observations=later).supports(EVENT))
        self.assertTrue(replace(self.gate, observations=later).supports(EVENT[::-1]))
        withdrawn = later.record(WORLD, KEY, 9, None)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'sensor'
            path.write_bytes(withdrawn.pack())
            restored = Observations.load(path, sha256(withdrawn.pack()).hexdigest())
            self.assertEqual(restored, withdrawn)
            self.assertFalse(replace(self.gate, observations=restored).accepts(TEXTS))
            for rev in (0, True, 7, 8, 9, 2**64, 10.0):
                with self.assertRaises(ValueError):
                    restored.record(WORLD, KEY, rev, EVENT)
            self.assertEqual(restored.record(WORLD, KEY, 10, EVENT).latest(KEY), EVENT)
            path.write_bytes(self.seen.pack())
            with self.assertRaises(ValueError):
                Observations.load(path, sha256(withdrawn.pack()).hexdigest())
        self.assertTrue(self.gate.supports(EVENT))

    def test_bad_content_even_under_correct_pin(self):
        raw = self.seen.pack()
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'sensor'
            for bad in (b'[]', b'{}', b'null', b'bad', raw+b' ',
                        raw.replace(b'"Roy"', b'"Ali"'), raw.replace(b',1,', b',true,'),
                        raw.replace(b'"history":', b'"history":[],"history":'),
                        raw.replace(b'"roots":["e","f"]', b'"roots":["e","e"]'),
                        raw.replace(b'"arrival"', b'[]'), raw.replace(b'"greets"', b'null')):
                self.assertNotEqual(bad, raw)
                path.write_bytes(bad)
                with self.assertRaises(ValueError):
                    Observations.load(path, sha256(bad).hexdigest())

    def test_real_host_with_unrelated_instruction(self):
        roles = RoleReader.fit([('Kay sees Tom', 'Kay', 'sees', 'Tom'),
                                ('Tom is the person Kay sees', 'Kay', 'sees', 'Tom')])
        guard = Guarded(Reader(roles, Neighbors({'L unused': (1, 0)})), Veto())
        names = ('Roy', 'Ali', 'Tom')
        model = Head.fit([(parse(t, names), 'Roy', 'Ali') for t in TEXTS], margin=0.)
        bound = Bound(guard, model, frozenset(names))
        counts = np.zeros((32, 4), dtype='<u4')
        counts[9, 0] = 1
        book = Book(WORLD, {'one': 'left', 'two': 'right'})
        expert = EventExpert('reader', WORLD, roles, counts, book,
                             Duet(bound, bound, TEXTS), self.gate)
        with self.assertRaises(ValueError):
            replace(expert, observer=bound)

        def proposals(installed):
            env = Environment([installed], {})
            query = request(WORLD, RULES, False, TEXTS)
            result = env.run(query, (WORLD, 'dh.conclusion'))
            self.assertFalse(result['faults'])
            self.assertIsNone(result['value'])
            self.assertEqual(len(result['facts']), 1)
            return [p['values'] for p in result['hypotheses']]

        self.assertEqual(proposals(expert), [(0,)])
        for teacher in ('one', 'two'):
            book = book.tell(WORLD, teacher, ('sees', 'spots'), True)
        self.assertTrue(book.resolve(('sees', 'spots')))
        taught = replace(expert, book=book)
        self.assertEqual(proposals(taught), [(0,)])
        for event in (EVENT[::-1], ('Roy', 'thanks', 'Ali'), ('Roy', 'greets', 'Tom'), None):
            stream = self.seen.record(WORLD, KEY, 2, event)
            gate = replace(self.gate, observations=stream)
            self.assertEqual(proposals(replace(taught, gate=gate)), [])
        self.assertEqual(proposals(taught), [(0,)])
