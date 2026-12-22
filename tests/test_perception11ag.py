"""Private head, region and paid-information boundaries. No network or torch required."""
import unittest
try:
    import numpy as np
except ImportError:
    np = None
else:
    from vibeweights.perception11ag import Ask, LocalHead, Regions, answer, side
    from vibeweights.school11ag import School


@unittest.skipIf(np is None, 'optional NumPy')
class Perception(unittest.TestCase):
    def test_expansion_restart_collision_and_withdrawal(self):
        school = School(lambda text: ('old', text))
        x = np.eye(3)
        school.teach('first', 'same', x, x)
        a = school.query('same', x)
        np.testing.assert_array_equal(a.argmax(1), range(3))
        school.teach('other', 'novel', np.eye(5), np.eye(5))
        with self.assertRaises(ValueError):
            school.teach('other', 'same', x, x)
        with self.assertRaises(ValueError):
            school.teach('wrong', 'same', x, x[:-1])
        school.teach('second', 'same', x, -x)
        self.assertFalse(np.array_equal(a, school.query('same', x)))
        other = School(school.text_reader, school.save())
        other.withdraw('second')
        self.assertEqual(other.query('same'), ('old', 'same'))
        np.testing.assert_array_equal(other.query('same', x), a)
        other.withdraw('first')
        self.assertIsNone(other.query('same', x))
        np.testing.assert_array_equal(other.query('novel', np.eye(5)).argmax(1), range(5))
        with self.assertRaises(KeyError):
            other.withdraw('absent')

    def test_dimensions_and_nonfinite(self):
        x = np.eye(3)
        head = LocalHead().fit(x, x)
        for bad in [np.eye(4), np.full((1, 3), np.inf)]:
            with np.errstate(invalid='ignore'), self.assertRaises(ValueError):
                head.scores(bad)

    def test_read_only_selected_reply(self):
        def blocked(*args):
            self.fail('unexpected teacher call')
        scores = np.eye(2)
        self.assertIsNone(side('Links oder rechts ?'))
        self.assertEqual(answer('rechts', scores, 0, blocked, blocked), 1)
        self.assertEqual(answer('hier', scores, 1, lambda: 'rechts', blocked), 1)
        self.assertEqual(answer('rechts', scores, 2, blocked, lambda i: scores[1-i]), 0)
        with self.assertRaises(ValueError):
            answer('rechts', scores, 3, blocked, blocked)

    def test_policy_requires_evidence_and_prices_queries(self):
        hints = [('links', 100), ('links', 5), ('?', 100)]
        p = Ask()
        self.assertEqual(p.choose('?', 100), 0)
        p.fit([p.context(*h) for h in hints], [[1,1,1], [0,0,1], [0,1,0]])
        self.assertEqual([p.choose(*h) for h in hints], [0,2,1])
        self.assertEqual(p.choose('?', 5), 0)
        expensive = Ask(1.1).fit([(True, False)], [[0,1,1]])
        self.assertEqual(expensive.choose('?', 100), 0)

    def test_region_order_and_geometry(self):
        class Image:
            width, height = 50, 20
            def crop(self, b):
                return b[:2]
        im = Image()
        regions = Regions.read(im, [(30, 0, 40, 10), (0, 10, 10, 20)], np.array)
        np.testing.assert_array_equal(regions.displacement(0, 1), [-30, 10])
        np.testing.assert_array_equal(regions.embeddings, [[30, 0], [0, 10]])
        for boxes in ([], [(0, 0, 60, 10)], [(5, 0, 4, 10)]):
            with self.assertRaises(ValueError):
                Regions.read(im, boxes, np.array)
