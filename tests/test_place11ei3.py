import unittest

from vibeweights.place11ei2 import resolve
from vibeweights.triad11du import parse


NAMES = ('Emil', 'Lara', 'Omar')


class PlaceTests(unittest.TestCase):
    def test_equal_places_cannot_name_an_actor(self):
        for anchor in ('at', 'by'):
            for verb in ('sees', 'greets'):
                subject = f'the person {anchor} the garage'
                for tail in (f'{subject} {verb} Omar', f'Omar {verb} {subject}'):
                    for other in ('at', 'by'):
                        report = f'with Emil {anchor} the garage and Lara {other} the garage {tail}'
                        self.assertEqual(resolve(parse(report, NAMES)), (True, None))

    def test_both_orders_and_unfamiliar_nouns(self):
        for x in ('at', 'by'):
            for y in ('at', 'by'):
                desc = f'while Emil is standing {x} the cottage and Lara waiting {y} the shed'
                for marker, place in ((x, 'cottage'), (y, 'shed')):
                    ref = f'the one {marker} the {place}'
                    for action in (f'{ref} sees Omar', f'Omar sees {ref}'):
                        for report in (desc+' '+action, action+' '+desc):
                            frame = parse(report, NAMES)
                            handled, simple = resolve(frame)
                            self.assertTrue(handled)
                            self.assertEqual(simple.people, frame.people)
                            self.assertEqual(simple.tokens.count(place), 2)
                            self.assertEqual(simple.verb, 'sees')

    def test_observing_a_place_is_not_being_there(self):
        for prefix in ('looking', 'pointing', 'leaving a package', 'not waiting',
                       'standing behind a picture', 'waiting at the table'):
            t = f'with Emil {prefix} at the shed and Lara waiting by the van the one at the shed sees Omar'
            self.assertEqual(resolve(parse(t, NAMES)), (True, None))

    def test_forward_reference_must_be_an_argument(self):
        s = 'with Emil at the shed and Lara by the van '
        for tail in ('the one by the shed sees Omar', 'the one at the shed door sees Omar',
                     'the one at the shed sees Omar today', 'Omar sees the one by the car'):
            self.assertEqual(resolve(parse(s+tail, NAMES)), (True, None))
        direct = 'with Emil by the van Omar sees Lara at the van'
        self.assertEqual(resolve(parse(direct, NAMES)), (False, None))

    def test_relative_must_resolve_before_any_fallback(self):
        for a, b, c in (('house', 'house', 'park'), ('house', 'shed', 'park')):
            t = (f'while Emil is at the {a} and Lara is at the {b} '
                 f'it is Omar whom the one at the {c} greets')
            self.assertEqual(resolve(parse(t, NAMES)), (True, None))
        t = 'while Emil waiting at the shed and Lara is at the dock it is Omar whom the one at the shed greets'
        frame = parse(t, NAMES)
        processed, short = resolve(frame)
        self.assertTrue(processed)
        self.assertEqual(short.people, frame.people)
        self.assertEqual(short.tokens[-4:], ('the', 'shed', '*', '#'))
