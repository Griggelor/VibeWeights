from copy import deepcopy
from random import Random
import unittest

from scripts.tasks11p import Law, WORLDS, materials, panel, render, witnesses
from vibeweights.induction11o import Induction
from vibeweights.journal11p import Journal
from vibeweights.routes11o import raw
from vibeweights.school10 import digest
from vibeweights.worlds11p import parse, Worlds
from oracle11p import validate


class WorldsTests(unittest.TestCase):
    def setUp(self):
        self.rows, self.offers = materials(1890)
        self.model = Induction().fit([(raw(x), *Law('classic')(x)) for x in self.rows[:32]])
        self.lessons = [(x, Law('plus')(x)) for x in self.rows]
        self.worlds = Worlds(self.model, self.lessons)
        self.book = Journal(self.worlds, 'trial', self.lessons)

    def test_surface_and_inactive_words(self):
        lex = {'flirnt': 1, 'welft': -1}
        for x in self.rows:
            for alt in (True, False):
                text = render(x, lex, alt)
                self.assertEqual(parse(text, lex), x)
                self.assertIsNone(parse(text, {}))

    def test_archive_survives_reopening_and_variable_depth(self):
        saved = self.model.state()
        sources = Worlds(self.model, self.lessons, depth=5)
        self.assertIn((4, 5), sources.paths)
        self.assertGreater(sources.trials, 0)
        self.assertEqual(saved, self.model.state())
        self.assertEqual(sources.models[0].state(), saved)
        for candidate in sources.voters(sources.start, Random(0)):
            candidate(self.rows[0])
        self.assertEqual(saved, self.model.state())

    def test_distinct_mechanisms_and_teacher(self):
        for tag in WORLDS:
            tasks = panel(1890, tag)
            validate([(x, Law(tag)(x)) for x in self.rows[:32]], tasks, tag)
            self.assertEqual(min(witnesses(tasks, tag)) == 0, tag == 'classic')

    def test_question_does_not_authorize_its_own_answer(self):
        start = self.book.scores[:]
        q = self.book.ask(1890, 0, 'invent', None)
        self.assertEqual(start, self.book.scores)
        correct = Law('plus')(q['ep'])
        changed = deepcopy(q)
        changed['ep'][0]['A'] += 1
        with self.assertRaises(ValueError):
            self.book.commit(correct, digest([changed, correct]))
        self.assertEqual(start, self.book.scores)
        self.book.commit(correct, digest([q, correct]))
        checkpoint = self.book.save()
        with self.assertRaises(ValueError):
            Journal.restore(self.worlds, 'different', self.lessons, *checkpoint)
        copy = Journal.restore(self.worlds, 'trial', self.lessons, *checkpoint)
        self.assertEqual(checkpoint, copy.save())
        copy.ask(1890, 1, 'invent', None)
        with self.assertRaises(ValueError):
            copy.commit(correct, digest([q, correct]))

    def test_refusal_is_not_training(self):
        self.book.scores = [1]+[0]*(len(self.book.scores)-1)
        before = self.book.scores[:]
        q = self.book.ask(1890, 0, 'selective', None)
        self.assertFalse(q['request'])
        self.book.commit(None, digest([q, None]))
        self.assertEqual(self.book.scores, before)
