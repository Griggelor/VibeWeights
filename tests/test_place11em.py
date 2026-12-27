import unittest
from itertools import product

from vibeweights.place11ei2 import resolve
from vibeweights.triad11du import parse


NAMES = ('Ira', 'Jana', 'Tom')


class ExtendedPlaceTests(unittest.TestCase):
    def test_exact_relation_and_reversed_order(self):
        markers = ('above', 'behind', 'under', 'below', 'near', 'beside', 'at', 'by')
        for left, right in product(markers, repeat=2):
            intro = f'while Ira is {left} the forge and Jana is {right} the depot'
            for rel, place in ((left, 'forge'), (right, 'depot')):
                ref = f'the person {rel} the {place}'
                for body in (f'it is Tom whom {ref} greets', f'Tom greets {ref}'):
                    for text in (intro+' '+body, body+' '+intro):
                        frame = parse(text, NAMES)
                        handled, simple = resolve(frame, extended=True)
                        self.assertTrue(handled)
                        self.assertEqual(simple.people, frame.people)
                        self.assertEqual(simple.tokens.count(place), 2)
                        clause = (('#', '*', 'the', place) if body.startswith('Tom') else
                                  ('the', place, '*', '#'))
                        self.assertEqual(simple.tokens[:4] if text.startswith(body) else
                                         simple.tokens[-4:], clause)
                wrong = 'under' if rel != 'under' else 'above'
                bad = parse(f'{intro} Tom greets the one {wrong} the {place}', NAMES)
                self.assertEqual(resolve(bad, extended=True), (True, None))

    def test_legacy_and_conflict(self):
        text = 'while Ira is behind the kiln and Jana is under the arch the one under the kiln greets Tom'
        frame = parse(text, NAMES)
        self.assertEqual(resolve(frame), (False, None))
        self.assertEqual(resolve(frame, extended=True), (True, None))

    def test_unlicensed_prefix_or_operator(self):
        for prefix in ('looking', 'not waiting', 'pointing', 'moving', 'is up'):
            text = (f'with Ira {prefix} behind the inn and Jana below the cliff '
                    'the one behind the inn greets Tom')
            self.assertEqual(resolve(parse(text, NAMES), extended=True), (True, None))

    def test_equal_landmarks_stay_open(self):
        text = 'with Ira above the bridge and Jana below the bridge Tom greets the one above the bridge'
        self.assertEqual(resolve(parse(text, NAMES), extended=True), (True, None))
