"""Independent controls on learned cue associations and opt-in DZ routing."""
from dataclasses import replace
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import refer11dz as dz
from vibeweights.assurance11do import Guarded, Veto
from vibeweights.neighbors11dk import Neighbors
from vibeweights.reader11dm import Reader
from vibeweights.reference11dz import Extension, locate
from vibeweights.roles11dg import RoleReader
from vibeweights.triad11du import Bound, Head, parse


NAMES = ('Rio', 'Uma', 'Paz')


def observer(base):
    roles = RoleReader.fit([('Kay sees Tom', 'Kay', 'sees', 'Tom'),
                            ('Tom is the person Kay sees', 'Kay', 'sees', 'Tom')])
    parent = Guarded(Reader(roles, Neighbors({'L unused': (1, 0)})), Veto())
    return Bound(parent, base, frozenset(NAMES))


class IncidentalAdjectives(unittest.TestCase):
    def test_existing_du_events_survive_nonreferential_ordinals(self):
        base = Head.fit(dz.du.material(), margin=dz.du.MARGIN)
        extra = Extension.fit(base, dz.lessons())
        self.assertEqual(sha256(base.pack()).hexdigest(), dz.du.PINS['context'])
        self.assertEqual(sha256(extra.pack()).hexdigest(), dz.PINS['linked'])
        old = observer(base)
        active = replace(old, model=extra)
        for text in ('While Uma is away Paz greets Rio at the first stop',
                     'While Uma is away Paz warmly greets Rio at the first stop',
                     'Paz warmly greets Rio near Uma on the second floor',
                     'Paz greets Rio near Uma on the second floor'):
            with self.subTest(text=text):
                gold = ('Paz', 'greets', 'Rio')
                self.assertEqual(old.model.predict(parse(text, NAMES)), gold)
                self.assertEqual(active.model.predict(parse(text, NAMES)), gold)
                for pair in permutations(NAMES, 2):
                    expected = None if 'Uma' in pair else gold
                    self.assertEqual(old.discover(text, pair), expected)
                    self.assertEqual(active.discover(text, pair), expected)


def lessons(property_mode=False, cues=('zabi', 'dego')):
    a, b, c = names = ('Fen', 'Ivy', 'Tal')
    prefix = f'{a} is {cues[0]} and {b} is {cues[1]} while' if property_mode else f'Of {a} and {b}'
    return [(parse(f'{prefix} {c} aids the {cue}', names), c, recipient)
            for cue, recipient in zip(cues, (a, b), strict=True)]


class LearnedBinding(unittest.TestCase):
    def setUp(self):
        # A visible, deliberately disagreeing fallback, independent of all cue words.
        self.base = Head((('index 0', 2., 0., 0.), ('index 1', 0., 2., 0.)), .25, True)

    def test_invented_cues_and_swapped_recipients_or_roles(self):
        for property_mode in (True, False):
            data = lessons(property_mode)
            normal = Extension.fit(self.base, data)
            swap = Extension.fit(self.base, [(f, a, data[1-i][2])
                                             for i, (f, a, b) in enumerate(data)])
            reverse = Extension.fit(self.base, [(f, b, a) for f, a, b in data])
            self.assertEqual(normal.families, swap.families)
            self.assertEqual(normal.families, reverse.families)
            self.assertNotEqual(normal.extra.weights, swap.extra.weights)
            self.assertNotEqual(normal.extra.weights, reverse.extra.weights)
            for a, b, c in permutations(NAMES):
                # For the property contrast, exchange the two descriptions as
                # well as the roster so a pure first/second lookup cannot pass.
                prefix = (f'{b} is dego and {a} is zabi and' if property_mode
                          else f'{a} and {b} are nearby when')
                for cue, chosen, other in [('zabi', a, b), ('dego', b, a)]:
                    f = parse(f'{prefix} {c} greets the {cue}', NAMES)
                    self.assertEqual(normal.predict(f), (c, 'greets', chosen))
                    self.assertEqual(swap.predict(f), (c, 'greets', other))
                    self.assertEqual(reverse.predict(f), (chosen, 'greets', c))

    def test_routing_without_weights_cannot_make_an_assignment(self):
        model = Extension.fit(self.base, lessons())
        zero = replace(model, extra=Head(tuple((k, 0., 0., 0.) for k, *_ in model.extra.weights),
                                         .25, True))
        for word in ('zabi', 'dego'):
            frame = parse(f'Of Rio and Uma Paz greets the {word}', NAMES)
            self.assertTrue(locate(frame, zero.families))
            self.assertIsNotNone(model.predict(frame))
            self.assertIsNotNone(self.base.predict(frame))
            self.assertIsNone(zero.predict(frame))

    def test_opposite_ordinal_conventions_can_coexist(self):
        other = [(f, a, 'Ivy' if b == 'Fen' else 'Fen')
                 for f, a, b in lessons(cues=('doma', 'neli'))]
        model = Extension.fit(self.base, lessons()+other)
        for word, who in [('zabi', 'Rio'), ('neli', 'Rio'), ('dego', 'Uma'), ('doma', 'Uma')]:
            frame = parse(f'Of Rio and Uma Paz greets the {word}', NAMES)
            self.assertEqual(model.predict(frame), ('Paz', 'greets', who))

    def test_opt_in_and_removal_with_real_persisted_extension(self):
        passive = observer(self.base)
        extension = Extension.fit(self.base, lessons())
        raw = extension.pack()
        with TemporaryDirectory() as work:
            path = Path(work)/'observer.dz'
            path.write_bytes(raw)
            pin = sha256(raw).hexdigest()
            with self.assertRaises(ValueError):
                Extension.load(path, pin, replace(self.base, margin=.5))
            active = replace(passive, model=Extension.load(path, pin, self.base))
        text = 'Of Rio and Uma Paz greets the zabi'
        for pair in permutations(NAMES, 2):
            expected = (None, 'other') if 'Uma' in pair else (('Paz', 'greets', 'Rio'), 'selected')
            self.assertEqual(active.route(text, pair), expected)
            self.assertEqual(active.route('Perhaps of Rio and Uma Paz greets the zabi', pair),
                             (None, 'operator'))
            self.assertEqual(active.route(text+' dego', pair), (None, 'uncertain'))
            other = text.replace('zabi', 'unknown')
            self.assertEqual(active.route(other, pair), passive.route(other, pair))
        self.assertEqual(passive.discover(text, ('Rio', 'Uma')), ('Rio', 'greets', 'Uma'))
        self.assertEqual(replace(active, model=active.model.base), passive)


if __name__ == '__main__':
    unittest.main()
