"""Hand-computed outcome risks and withdrawal across a real word-binding decision."""
import unittest
import numpy as np

from vibeweights.feedback11dh import Book
from vibeweights.open11df import Case
from vibeweights.questions11dh import priorities, choose, consult, loss


RULES = (('Al', 'gives', 'Bea', False), ('Al', 'takes', 'Bea', True))
OBS = ('Al', 'donates', 'Bea')


def equal(a, b):
    return 2.


class Review(unittest.TestCase):
    def setUp(self):
        self.data = np.zeros((32, 4), dtype='<u4')
        for offset, label in enumerate([2, 0, 1, 3]):
            self.data[8+offset, label] = 1
        self.case = Case(RULES, (OBS,), False)
        self.book = Book('world', {'a': 'source', 'b': 'second', 'clone': 'source'})

    def test_analysis_before_query(self):
        # Three equally likely meanings. No initial assertion, loss 2/3.
        # A true reply removes all loss, a false one leaves a tie with loss 1/2.
        a = priorities([self.case], self.data, equal)
        self.assertEqual(len(a), 2)
        for k, r in a.items():
            self.assertAlmostEqual(r.downstream, 1/3)
            self.assertAlmostEqual(r.local, 1/3)
            self.assertAlmostEqual(r.margin, 1/6)
            self.assertEqual(r.uses, 1)
        backward = Case(RULES, (OBS[::-1],), False)
        for r in priorities([backward], self.data, equal).values():
            self.assertEqual(r.downstream, 0.)
        records = priorities([self.case, self.case, backward], self.data, equal)
        self.assertAlmostEqual(records['gives', 'donates'].downstream, 2/3)
        self.assertEqual(choose(a, 'downstream', 1), (('gives', 'donates'),))
        for bad in [True, -1, 3, 1.0]:
            with self.assertRaises(ValueError):
                choose(a, 'local', bad)
        self.assertEqual(loss(0, [0., 1., 0., 0., 0.]), 5)
        self.assertEqual(loss(0, [0., 0., 0., 1., 0.]), 4)
        self.assertEqual(loss(None, [.3, .2, .5, 0., 0.]), .5)

    def test_order_is_sensitive_to_downstream_impact(self):
        irrelevant = Case(RULES, (('Bea', 'asks', 'Al'),), False)
        records = priorities([self.case, irrelevant, irrelevant], self.data, equal)
        self.assertEqual(choose(records, 'local', 1)[0][1], 'asks')
        self.assertEqual(choose(records, 'margin', 1)[0][1], 'asks')
        self.assertEqual(choose(records, 'downstream', 1)[0][1], 'donates')

    def test_origins_and_contradiction(self):
        def read(book):
            return consult(self.case, self.data, equal, book, 'world')

        q, rival = ('gives', 'donates'), ('takes', 'donates')
        first = self.book.tell('world', 'a', q, True)
        confirmed = first.tell('world', 'b', q, True)
        self.assertEqual(read(confirmed), 0)
        self.assertIsNone(read(first.tell('world', 'clone', q, True)))
        self.assertIsNone(read(first.tell('world', 'b', q, False)))
        self.assertIsNone(read(confirmed.withdraw('world', 'b', q)))
        wrong = confirmed.tell('world', 'a', rival, True).tell('world', 'b', rival, True)
        self.assertIsNone(read(wrong))
        self.assertEqual(read(confirmed), 0)
        with self.assertRaises(ValueError):
            consult(self.case, self.data, equal, confirmed, 'elsewhere')
