import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from vibeweights.assurance11do import Guarded, Veto, Inquiry, features
from vibeweights.neighbors11dk import Neighbors
from vibeweights.reader11dm import Reader
from vibeweights.roles11dg import RoleReader


class Assurance(unittest.TestCase):
    def setUp(self):
        self.names = ('Anne', 'Bo')
        self.reader = Reader(RoleReader.fit([('Anne sees Bo', 'Anne', 'sees', 'Bo')]),
                             Neighbors({'L #': (2, 0)}))
        self.old = [('Cleo sees Dave', ('Cleo', 'Dave'))]
        self.items = ('Anne and Bo near the boats', 'Anne and Bo beside the cups',
                      'Anne feeds Bo', 'If Anne feeds Bo')
        self.model = Inquiry(self.reader, self.old, self.items, self.names)

    def test_selection_relabel_and_protection(self):
        alt = Inquiry(self.reader, self.old, self.items[::-1], self.names[::-1])
        history = {}
        for _ in self.items:
            q = self.model.ask(history)
            self.assertEqual(q, alt.ask(history))
            self.assertNotIn(q, history)
            history[q] = q == self.items[2]
            self.assertEqual(self.model.fit(history), alt.fit(dict(reversed(history.items()))))
        self.assertIsNone(self.model.ask(history))
        veto = self.model.fit(history)
        self.assertTrue(all(' ' in p for p in veto.patterns))
        self.assertTrue(veto.patterns)
        model = Guarded(self.reader, veto)
        self.assertIsNone(model.discover(self.items[1], self.names))
        self.assertEqual(model.discover('Zoe calls Jon', ('Jon', 'Zoe')), ('Zoe', 'calls', 'Jon'))
        self.assertEqual(self.model.fit({self.items[2]: False}), Veto())
        for test in ({'bad': True}, {self.items[0]: 1}):
            with self.assertRaises(ValueError):
                self.model.ask(test)

    def test_absence_of_identity_and_invalid_observations(self):
        fn = lambda s, n: features(self.reader.roles, s, n)
        self.assertEqual(fn(self.items[0], self.names),
                         fn('Jon and Zoe near the racks', ('Zoe', 'Jon')))
        with self.assertRaises(ValueError):
            fn('Anne runs', self.names)
        with self.assertRaises(ValueError):
            Inquiry(self.reader, self.old, self.items*2, self.names)
        with self.assertRaises(ValueError):
            Inquiry(self.reader, [], self.items, self.names)
        for text, path in (('Anne never sees Bo', 'operator'), ('Anne sees', 'malformed')):
            self.assertEqual(Guarded(self.reader, Veto(frozenset({'never'}))).read(
                text, self.names).path, path)

    def test_guard_does_not_consult_supplement(self):
        reader = Reader(self.reader.roles, self.reader.local, choice=lambda *_: self.fail())
        text = 'Around cars nearby Anne quietly thanks the visitor called Bo'
        self.assertEqual(self.reader.read(text, self.names).path, 'uncertain')
        model = Guarded(reader, Veto(frozenset({'around *'})))
        self.assertEqual(model.read(text, self.names).path, 'learned')

    def test_snapshot(self):
        veto = Veto(frozenset({'and #'}))
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/'snapshot'
            p.write_bytes(veto.pack())
            pin = sha256(veto.pack()).hexdigest()
            self.assertEqual(Veto.load(p, pin), veto)
            for raw in [veto.pack()+b' ', b'[]', b'{"patterns":[true]}',
                        b'{"schema":"vw-do-1","patterns":["a","a"]}']:
                p.write_bytes(raw)
                for key in (pin, sha256(raw).hexdigest()):
                    with self.assertRaises(ValueError):
                        Veto.load(p, key)
        for invalid in [set(), frozenset({1}), frozenset({'bad-name'}), frozenset({'a b c d'})]:
            with self.assertRaises(ValueError):
                Veto(invalid)
