import json
import unittest

from scripts.tasks11o import panels, training
from vibeweights.continuation11n import Pupil
from vibeweights.continuation11o import Course
from vibeweights.curriculum11n import vocabulary
from vibeweights.development11m import Course as Parent
from vibeweights.meaning11m import evidence
from vibeweights.routes11o import POLICIES, execute, raw, read, Routes
from vibeweights.school10 import encode


class RoutesTests(unittest.TestCase):
    def setUp(self):
        self.words = vocabulary(1701)
        self.phases = training(1790, self.words)
        self.ancestor = Parent(dict(shared=[[.2, -.3, .7, .1]], heads={'old': [1., 0.]}), 'prior')
        facts = {w: evidence('Lager', w, 10, 4, 2, sign, 0) for w, sign in self.words.items()}
        self.parent = Pupil(self.ancestor, 'n', 'active', facts)
        self.course = Course(self.parent, 'o')

    def test_surface_and_positional_control(self):
        data = panels(1790, self.words)
        for (one, *_), (two, *_) in zip(data['cycle'], data['alternate']):
            expected = read(one, self.words)
            self.assertEqual(expected, read(two, self.words))
            self.assertEqual(expected, read(one, self.words, positional=True))
        self.assertNotEqual(expected, read(two, self.words, positional=True))
        self.assertIsNone(read(one, {}))
        self.assertIsNone(read(one + ' Stand Rot 1.', self.words))
        self.assertIsNone(read(one[:-1], self.words))

    def test_underdetermination_and_counterevidence(self):
        route = Routes()
        route.model.fit([(raw(read(t, self.words)), a, b) for t, a, b in self.phases[0]])
        samples = [read(t, self.words) for t, *_ in self.phases[2]]
        for x in samples:
            self.assertEqual(len({execute(route.model, x, i) for i in [3, 10, 12]}), 1)
        self.assertEqual(len(route.leaders), len(POLICIES))
        for x in samples:
            route.observe(x, execute(route.model, x, 0))
        self.assertIn(0, route.leaders)
        self.assertEqual(route.state(), Routes.restore(json.loads(encode(route.state()))).state())

    def test_longer_sequences_and_removed_node(self):
        route = Routes()
        route.model.fit([(raw(read(t, self.words)), a, b) for t, a, b in self.phases[0]])
        ep = ({'a': 5, 'b': 1}, [('a', 'b', 5, 1, 2)]*30, 60)
        self.assertEqual(execute(route.model, ep, 3), (1, 1))
        self.assertEqual(execute(route.model, ep, 0), (0, 1))
        for node in route.model.parents():
            self.assertEqual(execute(route.model, ep, 3, node), (0, 1))
        self.assertEqual(execute(route.model, ep, 3), (1, 1))

    def test_protected_parent_restart_and_receipt(self):
        original = self.parent.save()
        self.course.advance(self.phases[0])
        saved = self.course.save()
        restored = Course.restore(self.ancestor, self.parent, 'o', *saved)
        self.course.advance(self.phases[1])
        restored.advance(self.phases[1])
        self.assertEqual(self.course.save(), restored.save())
        self.assertEqual(original, self.parent.save())
        with self.assertRaises(ValueError):
            Course.restore(self.ancestor, self.parent, 'foreign', *saved)
        with self.assertRaises(ValueError):
            Course.restore(self.ancestor, self.parent, 'o', self.course.save()[0], saved[1])
        self.course.pupil._projection = ((0.,)*4,)
        with self.assertRaises(ValueError):
            self.course.save()

    def test_withdrawal_changes_first_fit(self):
        self.course.advance(self.phases[0], omit=1)
        fresh = Course(self.parent, 'o')
        fresh.advance(self.phases[0][:1]+self.phases[0][2:])
        self.assertEqual(self.course.pupil.save(), fresh.pupil.save())
        self.assertEqual(self.course.open.state(), fresh.open.state())
        self.assertEqual(self.course.fixed.state(), fresh.fixed.state())
        self.assertEqual(self.course.open.checks, 31)
