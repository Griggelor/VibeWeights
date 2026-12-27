import unittest

from vibeweights.assurance11do import Guarded, Veto
from vibeweights.neighbors11dk import Neighbors
from vibeweights.reader11dm import Reader
from vibeweights.rivals11dt import apply, learn
from vibeweights.roles11dg import RoleReader


class Revision(unittest.TestCase):
    def setUp(self):
        self.roles = RoleReader.fit([('Sue sees Max', 'Sue', 'sees', 'Max')])
        self.names = ('Max', 'Sue')
        self.reader = Guarded(Reader(self.roles, Neighbors({'L #': (1, 0)})),
                              Veto(frozenset({'very far'})), Veto(frozenset({'the *'})))
        self.yes = 'Sue sees Max in place of the coach'
        self.no = 'Sue sees the coach in place of Max'

    def test_new_words_and_reverse_roles(self):
        veto = learn(self.roles, self.names, self.yes, self.no)
        self.assertIn('place of #', veto.patterns)
        model = apply(self.reader, veto)
        self.assertIs(model.reader, self.reader.reader)
        self.assertIs(model.solo, self.reader.solo)
        self.assertNotIn('place of #', self.reader.veto.patterns)
        name = ('Zoe', 'Tom')
        negative = 'The pilot in place of Tom visits Zoe'
        self.assertEqual(self.reader.discover(negative, name), ('Tom', 'visits', 'Zoe'))
        self.assertIsNone(model.discover(negative, name))
        positive = 'Tom in place of the pilot visits Zoe'
        self.assertEqual(model.discover(positive, name), ('Tom', 'visits', 'Zoe'))
        self.assertIsNone(model.discover('Tom visits Zoe very far away', name))
        self.assertIsNone(model.discover('Tom and Zoe beside the ships', name))
        self.assertEqual(apply(model, veto), model)

    def test_invalid_or_uninformative(self):
        for other in (self.yes, self.no+' here', self.no.replace('Sue', 'Zoe'), 3):
            with self.assertRaises(ValueError):
                learn(self.roles, self.names, self.yes, other)
        with self.assertRaises(ValueError):
            learn(self.roles, self.names, 'Max sees Sue', 'Sue sees Max')
        with self.assertRaises(ValueError):
            apply(self.reader, object())

    def test_wrong_direction_damages_positive(self):
        opposite = learn(self.roles, self.names, self.no, self.yes)
        changed = apply(self.reader, opposite)
        self.assertIsNotNone(self.reader.discover(self.yes, self.names))
        self.assertIsNone(changed.discover(self.yes, self.names))
        self.assertIsNotNone(changed.discover(self.no, self.names))
