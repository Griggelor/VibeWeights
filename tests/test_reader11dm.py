import unittest

from vibeweights.neighbors11dk import Neighbors
from vibeweights.reader11dm import Reader
from vibeweights.roles11dg import RoleReader


class Routes(unittest.TestCase):
    def setUp(self):
        self.roles = RoleReader((2, 1, 2), frozenset('s'), frozenset(('is', 'as')))
        self.names = ('Alice', 'Bo')
        self.local = Neighbors.fit(self.roles, [('Alice helps Bo by cups', self.names, 'helps')])

    def test_priority_and_veto(self):
        def forbidden(*args):
            self.fail('unexpected fallback')
        r = Reader(self.roles, self.local, choice=forbidden)
        for text in ['Alice helps Bo', 'Alice helps Bo by cups']:
            self.assertEqual(r.discover(text, self.names), ('Alice', 'helps', 'Bo'))
        for text in ['Alice never helps Bo', 'Alice helps Bo and calls Bo',
                     'Alice helps or calls Bo', 'If Alice helps Bo',
                     'Alice thinks Bo helps', 'Alice reportedly helps Bo',
                     'By desks Alice helps Bo by cups', 'Alice helps Bo helps',
                     'alice helps Bo', 'Alice calls Bo?', 'Alice and Bo']:
            self.assertIsNone(r.discover(text, self.names))

    def test_external_path_is_lazy_counted_and_scoped_to_candidates(self):
        trace = []

        def decide(a, b):
            trace.append((a, b))
            return b
        text = 'Around cars nearby Alice quietly thanks the visitor called Bo'
        self.assertEqual(Reader(self.roles, self.local).read(text, self.names).path, 'uncertain')
        r = Reader(self.roles, self.local, choice=decide)
        self.assertEqual(r.discover(text, self.names[::-1]), ('Alice', 'thanks', 'Bo'))
        self.assertEqual(trace, [('cars', 'thanks')])
        self.assertIsNone(Reader(self.roles, self.local, choice=lambda *_: None).discover(text, self.names))
        with self.assertRaises(ValueError):
            Reader(self.roles, self.local, choice=lambda *_: 'new').discover(text, self.names)
        with self.assertRaises(ValueError):
            Reader(self.roles, self.local, choice=decide, lesson=self.local)
