"""State, evidence and bit boundaries for active tuition."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from vibeweights.inquiry11ek import Inquiry, priorities
from vibeweights.experts11el import Council
from vibeweights.world11eh import School


SEED = (('red hill', 'land'), ('red hut', 'land'), ('blue bay', 'sea'), ('blue boat', 'sea'))


class InquiryTest(unittest.TestCase):
    def test_strict_shapes(self):
        for seed, offers in [(('ab', 'cd'), ['z x']), (SEED, 'abc'), (SEED, ['x y', 'y x']),
                             (SEED, ['red hill']), (SEED, ['nicht blau'])]:
            with self.assertRaises(ValueError):
                Inquiry(seed, offers)

    def test_no_evidence_left(self):
        s = Inquiry([('x','a'), ('y','b')], ['x y','x z','y z'])
        for label in ('a', 'b', 'a'):
            s.answer(s.next_question('direct'), label)
        self.assertEqual(len(s.log), 3)
        self.assertIsNone(s.router.route('x y z', 1)[0])

    def test_denial_survives_restart(self):
        for reject in ('ambiguous', 'unknown'):
            s = Inquiry(SEED, ['x y', 'x z', 'x t'])
            for label in (reject, 'land', 'land'):
                s.answer(s.next_question('direct'), label)
            school = School('try', s.router, ('pear','plum'), ('berry',), ('source',))
            c = Council.from_school(school)
            c = Council.unpack(c.pack(), sha256(c.pack()).hexdigest())
            with TemporaryDirectory() as work:
                path = Path(work)/'state'
                path.write_bytes(school.pack())
                restored = School.load(path, sha256(school.pack()).hexdigest())
            for router in (restored.router, c.school.router):
                self.assertEqual(router.route('x alone')[0], 'land')
                for t in ('x y', 'y x', 'nicht x', 'kein red', 'blue red'):
                    self.assertIsNone(router.route(t)[0])

    def test_recurrence_and_answer_effect(self):
        pool = tuple('reef '+w+' out'+w+' tiny'+w+' rock'+w for w in ('a','b','c','d')) + (
            'rose oak wood leaf', 'beach salt sun', 'tree pine apple')
        def choose(offers):
            s = Inquiry(SEED, offers)
            q = s.next_question()
            self.assertEqual(q.kind, 'word')
            s.answer(q, 'land')
            self.assertEqual(s.router.route(q.item+' more')[0], 'land')
            self.assertLess(len(s.gaps()), len(s.bags))
            return q
        self.assertEqual(choose(pool), choose(reversed(pool)))

    def test_native_margins_and_invalid_inputs(self):
        words = ('blue', 'green', 'red', 'yellow')
        vectors = np.array([[1.,0.], [.7,.6], [0.,1.], [.5,.5]])
        d = priorities(SEED, words, vectors)
        self.assertEqual(d, priorities(SEED, words, vectors*7+1))
        self.assertGreater(d['red'], d['green'])
        for x in (np.ones_like(vectors), vectors[:2], np.full_like(vectors, np.nan)):
            with self.assertRaises(ValueError):
                priorities(SEED, words, x)

    def test_scene_coincidence_is_not_a_confirmed_word(self):
        for confirm in (True, False):
            s = Inquiry(SEED, ('de boom', 'de lamp', 'de ster'), confirm=confirm)
            for _ in range(2):
                s.answer(s.next_question('direct'), 'sea')
            self.assertEqual(s.router.route('de wiese')[0], None if confirm else 'sea')
            if confirm:
                self.assertIn('de ster', s.gaps())
                self.assertEqual(s.support['de']['sea'], 2)

    def test_priorities_do_not_certify_an_answer(self):
        s = Inquiry(SEED, ('green red', 'brown child', 'yellow toy', 'pink lamp'), confirm=True)
        hints = {w: 2000 if w == 'pink' else 0 for w in s.words}
        q = s.next_question(hints=hints)
        self.assertEqual(q.item, 'pink')
        s.answer(q, 'unknown')
        self.assertIsNone(s.router.route('pink new')[0])
        self.assertNotEqual(s.next_question(hints=hints).item, 'pink')
