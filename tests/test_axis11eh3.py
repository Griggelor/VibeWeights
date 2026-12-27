from hashlib import sha256
import unittest

import numpy as np

from vibeweights.axis11eh3 import Axis
from vibeweights.world11eh import Router


LESSONS = (('moss wet', 'hill'), ('moss dry', 'hill'), ('foam wet', 'sea'), ('foam dry', 'sea'))
WORDS = ('dry', 'foam', 'kelp', 'leaf', 'moss', 'wet')
VECTORS = [[0, 1], [-1, 0], [-4, 0], [3, 0], [1, 0], [0, -1]]


class AxisTests(unittest.TestCase):
    def test_axis_orientation_and_reload(self):
        axis = Axis.fit(LESSONS, WORDS, VECTORS)
        self.assertEqual(axis.scores, (('kelp', -1000), ('leaf', 1000)))
        self.assertEqual(axis.route('kelp'), ('sea', 'projected'))
        self.assertEqual(axis.route('leaf moss'), ('hill', 'selected'))
        for text in ('leaf foam', 'not moss', 'foam moss', 'wet dry', None):
            self.assertIsNone(axis.route(text)[0])
        raw = axis.pack()
        pin = sha256(raw).hexdigest()
        self.assertEqual(Axis.unpack(axis.router, raw, pin), axis)
        with self.assertRaises(ValueError):
            Axis.unpack(axis.router, raw+b' ', pin)
        changed = Router.fit(LESSONS+(('foam lake', 'sea'),))
        with self.assertRaises(ValueError):
            Axis.unpack(changed, raw, pin)

    def test_no_centering_on_test_data(self):
        axis = Axis.fit(LESSONS, WORDS, VECTORS)
        extended = Axis.fit(reversed(LESSONS), WORDS+('zzz',), VECTORS+[[100000, 30]])
        self.assertEqual(extended.scores[:-1], axis.scores)
        rotated = np.asarray(VECTORS)[:, ::-1]+11
        self.assertEqual(Axis.fit(LESSONS, WORDS, rotated), axis)

    def test_veto_and_minimum(self):
        axis = Axis(Router.fit(LESSONS), (('a', 120), ('b', -60), ('c', -59)))
        self.assertEqual(axis.route('a c')[0], 'hill')
        self.assertEqual(axis.route('b')[0], None)
        self.assertEqual(axis.route('a b'), (None, 'conflict'))
        self.assertEqual(axis.route('moss b'), (None, 'conflict'))
        self.assertEqual(axis.route('a', 1001)[0], None)
        for limits in ((True, 1), (12, 0), (12, 13)):
            with self.assertRaises(ValueError):
                axis.route('a', *limits)

    def test_corruption_and_degeneracy(self):
        for matrix in (np.ones((6, 2)), [[1, np.inf]]*6, VECTORS[:-1], [['a']]*6):
            with self.assertRaises(ValueError):
                Axis.fit(LESSONS, WORDS, matrix)
        for scores in ((('moss', -10),), (('abc', 1001),), (('a', True),),
                       (('b', 1), ('a', 2)), (('a b', 1),)):
            with self.assertRaises(ValueError):
                Axis(Router.fit(LESSONS), scores)
