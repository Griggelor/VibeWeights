"""Phrase-level checks independent of fitted gates, weights and evaluation texts."""
from itertools import permutations
from unittest import TestCase

from vibeweights.attribute11ea import detect
from vibeweights.phrases11eb2 import refine
from vibeweights.triad11du import parse


NAMES = ('Dan', 'Rita', 'Joe')


class PhraseTest(TestCase):
    def test_only_introductions_change(self):
        for a, b, c in permutations(NAMES):
            for x, y in (('manager', 'reporter'), ('reporter', 'manager')):
                text = f'with {a} appointed as a {x} and {b} employed as a {y} {c} greets the {x}'
                expected = f'with {a} as {x} and {b} as {y} {c} greets the {x}'
                frame = parse(text, NAMES)
                self.assertIsNone(detect(frame, parallel=True))
                result = refine(frame)
                self.assertEqual(result, parse(expected, NAMES))
                self.assertEqual(len(detect(result, parallel=True)), 1)
                self.assertIsNone(refine(result))
                self.assertEqual(frame, parse(text, NAMES))

    def test_reversed_clause_and_double_reference(self):
        for text, expected, count in (
            ('the person in lilac greets Dan while Joe is in beige and Rita is draped in lilac',
             'the person in lilac greets Dan while Joe as beige and Rita as lilac', 1),
            ('the artist greets the singer while Joe is here and Dan is employed as a singer and Rita is hired as an artist',
             'the artist greets the singer while Joe is here and Dan as singer and Rita as artist', 2),
            ('with Joe posted at the fort and Rita stationed at the dock the one at the dock greets Dan',
             'with Joe as fort and Rita as dock the one at the dock greets Dan', 1),
        ):
            with self.subTest(text=text):
                result = refine(parse(text, NAMES))
                self.assertEqual(result, parse(expected, NAMES))
                self.assertEqual(len(detect(result, parallel=True)), count)

    def test_counterexamples(self):
        stem = 'with Dan hired as a coach and Joe appointed as a tutor '
        for text in (
            stem + 'Rita greets the coach driver',
            stem + 'Rita greets the artist',
            stem + 'Rita never greets the coach',
            stem + 'Rita greets the tutor near the tutor',
            stem + 'Rita greets the tutor near the coach',
            stem + 'the tutor greets Rita near a coach',
            stem.replace('a tutor', 'a coach') + 'Rita greets the coach',
            stem.replace('appointed as', 'next to') + 'Rita greets the coach',
            stem.replace('and', 'or') + 'Rita greets the coach',
            'Rita greets Joe near the fort while Dan is posted at the fort',
            'the one in tan greets Joe while Dan is draped in tan and Rita is on duty',
            'with Rita employed as an artist Dan greets Joe at the artist fair',
        ):
            with self.subTest(text=text):
                self.assertIsNone(refine(parse(text, NAMES)))
