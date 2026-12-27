from hashlib import sha256
from dataclasses import replace
import unittest

from vibeweights.credit11ep import Credit, Review, Trial
from vibeweights.demand11eo import Need


def reboot(book):
    raw = book.pack()
    return Credit.unpack(raw, sha256(raw).hexdigest())


class CreditTest(unittest.TestCase):
    def setUp(self):
        self.a = Trial('quiz', 1, 'a'*64, 'b'*64, 'top', 'coin')
        self.b = Trial('quiz', 1, 'b'*64, 'c'*64, 'sea', 'rose')
        self.book = Credit('quiz')
        for t in (self.a, self.b):
            self.book.register(t)
        self.ok = Review(self.a.key, 1, 2, 6, 0)
        self.needs = (Need('c'*64, 'sea', 'new', 3), Need('c'*64, 'top', 'new', 1))

    def choice(self, epoch, book=None):
        return (book or self.book).select(self.needs, epoch, snapshot='c'*64, scope='quiz').world

    def test_revision_and_clock(self):
        self.assertEqual(self.choice(1), 'sea')
        self.book.review(self.ok)
        self.book.review(Review(self.b.key, 1, 2, 0, 0))
        self.assertEqual(self.choice(2), 'top')
        self.assertFalse(self.book.review(self.ok))
        self.book.review(Review(self.a.key, 2, 5, 0, 2))
        self.assertEqual(self.choice(5), 'sea')
        self.assertEqual(self.book.estimates(5), {'top': (-4., .5), 'sea': (0., .5)})
        self.assertEqual(self.choice(5, reboot(self.book)), 'sea')
        with self.assertRaises(ValueError):
            self.book.review(self.ok)
        with self.assertRaises(ValueError):
            self.choice(2)

    def test_missing_is_not_zero_and_late_does_not_refresh_age(self):
        self.assertEqual(self.book.estimates(5), {})
        self.book.review(replace(self.ok, arrived=5))
        self.assertEqual(self.book.estimates(5), {'top': (3., .5)})
        self.assertEqual(reboot(self.book).estimates(8), {'top': (1.5, .25)})
        self.book.review(Review(self.b.key, 1, 5, 0, 0))
        self.assertIn('sea', self.book.estimates(5))

    def test_identity_and_boundaries(self):
        before = self.book.pack()
        for bad in (replace(self.ok, arrived=1), replace(self.ok, key='a'*64)):
            with self.assertRaises(ValueError):
                self.book.review(bad)
        for t in (self.a, replace(self.a, scope='elsewhere'), replace(self.a, after='c'*64)):
            with self.assertRaises(ValueError):
                self.book.register(t)
        with self.assertRaises(ValueError):
            self.book.select(self.needs, 3, snapshot='d'*64, scope='quiz')
        for kw in (dict(wrong=True), dict(right=-1), dict(revision=0), dict(arrived=2.5)):
            with self.assertRaises(ValueError):
                replace(self.ok, **kw)
        self.assertEqual(before, self.book.pack())
        for s in (before+b' ', b'[]', b'{"scope":"x","scope":"y"}'):
            with self.assertRaises(ValueError):
                Credit.unpack(s, sha256(s).hexdigest())

    def test_reordered_delivery_and_serialization(self):
        self.book.review(self.ok)
        self.book.register(replace(self.b, before='c'*64, after='d'*64, epoch=3))
        self.book.review(Review(self.b.key, 2, 5, 4, 0))
        self.assertFalse(self.book.review(self.ok))
        self.assertEqual(self.book.pack(), reboot(self.book).pack())
        with self.assertRaises(ValueError):
            self.book.review(replace(self.ok, revision=2, arrived=4))


class ExperienceTests(unittest.TestCase):
    def test_bad_fork_and_back_edge(self):
        a = Trial('quiz', 0, 'a'*64, 'b'*64, 'sea', 'rose')
        book = Credit('quiz')
        book.register(a)
        for ledger in (book, reboot(book)):
            with self.assertRaises(ValueError):
                ledger.register(replace(a, after='c'*64, cue='star'))
            with self.assertRaises(ValueError):
                ledger.register(replace(a, before='b'*64, after='a'*64))
            with self.assertRaises(ValueError):
                ledger.select((Need('a'*64, 'sea', 'star', 2),), 0,
                              snapshot='a'*64, scope='quiz')

    def test_correction_does_not_change_forecast_history(self):
        from vibeweights.credit11ep import Mixture
        book = Mixture('quiz')
        a = Trial('quiz', 0, 'a'*64, 'b'*64, 'sea', 'rose')
        b = Trial('quiz', 4, 'b'*64, 'c'*64, 'sea', 'star')
        book.register(a)
        book.review(Review(a.key, 1, 1, 8, 0))
        book.register(b)
        self.assertEqual(book.shares(4), (.5, .5))
        book.review(Review(a.key, 2, 5, 0, 0))
        # At time 4 predictions were 16/3 (mass .5, prior 4) and 8.
        # The correction at time 5 cannot turn them both into zero.
        book.review(Review(b.key, 1, 5, 8, 0))
        self.assertAlmostEqual(book.shares(5)[0], 1/(2+(16/3-8)**2))
        book.review(Review(b.key, 2, 6, 0, 1))
        self.assertGreater(book.shares(6)[0], .5)
        raw = book.pack()
        restored = Mixture.unpack(raw, sha256(raw).hexdigest())
        self.assertEqual(restored.shares(6), book.shares(6))
        self.assertEqual(restored.pack(), raw)
        with self.assertRaises(ValueError):
            Mixture.unpack(raw, 'a'*64)
        with self.assertRaises(ValueError):
            restored.review(Review(b.key, 1, 5, 8, 0))
        with self.assertRaises(ValueError):
            restored.shares(4)

    def test_reserve_before_late_observation(self):
        from vibeweights.credit11ep import Mixture
        book = Mixture('quiz')
        a = Trial('quiz', 0, 'a'*64, 'b'*64, 'sea', 'rose')
        b = Trial('quiz', 4, 'b'*64, 'c'*64, 'sea', 'star')
        book.register(a)
        needs = (Need('b'*64, 'sea', 'star', 2),)
        book.select(needs, 4, scope='quiz', snapshot='b'*64)
        with self.assertRaises(ValueError):
            book.review(Review(a.key, 1, 4, 8, 0))
        with self.assertRaises(ValueError):
            book.register(replace(b, cue='pear'))
        with self.assertRaises(ValueError):
            book.pack()
        book.register(b)
        book.review(Review(a.key, 1, 4, 8, 0))
        book.review(Review(b.key, 1, 5, 8, 0))
        self.assertEqual(book.shares(5), (.5, .5))
        book.select((Need('c'*64, 'sea', 'coin', 1),), 5, scope='quiz', snapshot='c'*64)
        book.cancel()
        self.assertTrue(book.pack())
