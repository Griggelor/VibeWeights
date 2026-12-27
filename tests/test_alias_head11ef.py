"""Synthetic lexical evidence and fixed, independently specified role weights."""
from dataclasses import replace
from hashlib import sha256
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from vibeweights.alias11ef import AliasHead, Lexicon
from vibeweights.assurance11do import Guarded, Veto
from vibeweights.attribute11ea import Open
from vibeweights.intake11ec import Intake
from vibeweights.neighbors11dk import Neighbors
from vibeweights.reader11dm import Reader
from vibeweights.roles11dg import RoleReader
from vibeweights.reference11dz import Extension
from vibeweights.select11eb import Gate, Selector
from vibeweights.triad11du import Bound, Head, parse


TERMS = ('cook', 'pilot')
CUES = ('aviator', 'chef')
LEX = Lexicon(TERMS, CUES, bytes([129, 127, 127, 129]))
NAMES = ('Emil', 'Lara', 'Omar')
TEXT = 'With Emil as the cook and Lara as the pilot Omar greets the chef'


class LexiconTest(unittest.TestCase):
    def test_signed_view_and_decision_boundaries(self):
        row = LEX.row('aviator')
        self.assertEqual(list(row), [-127, 127])
        with self.assertRaises(TypeError):
            row[0] = 0
        for high, low, result in ((13, 7, 'cook'), (13, 8, None), (12, -127, None),
                                  (127, 127, None), (-1, -127, None), (13, -1, 'cook')):
            lex = Lexicon(TERMS, ('chef',), bytes([high % 256, low % 256]))
            for pair in permutations(TERMS):
                self.assertEqual(lex.choose('chef', *pair), result)
        for args in (('guest', *TERMS), ('chef', 'cook', 'cook'),
                     ('chef', 'guest', 'pilot'), ('chef', 'cook', 'guest')):
            self.assertIsNone(LEX.choose(*args))

    def test_sorted_word_alignment_centering_and_invariance(self):
        # Alphabetical rows aviator, chef, cook, pilot. Target cosines +/- 3/5.
        vectors = np.array([[-3, -4], [3, 4], [1, 0], [-1, 0]], dtype=float)
        expected = bytes([180, 76, 76, 180])
        for x in (vectors, vectors[:, ::-1]*5+[13, -20]):
            original = x.copy()
            self.assertEqual(Lexicon.from_vectors(TERMS, CUES, x).data, expected)
            np.testing.assert_array_equal(x, original)
        for x in (np.zeros((4, 1)), np.eye(3), np.ones((4, 0)), np.ones(4),
                  [[1], [0], [1], [-2]], [[1], [np.nan], [2], [3]],
                  np.full((4, 2), np.inf)):
            with self.assertRaises(ValueError):
                Lexicon.from_vectors(TERMS, CUES, x)

    def test_rectangular_projection_has_one_signed_row_per_cue(self):
        # The last term has cosines -3/5 and -4/5 with the two cue axes.
        points = [[3, 0], [0, 4], [0, 4], [3, 0], [-6, -8]]
        lex = Lexicon.from_vectors((*TERMS, 'writer'), CUES, points)
        self.assertEqual(list(lex.row('aviator')), [0, 127, -76])
        self.assertEqual(list(lex.row('chef')), [127, 0, -102])

    def test_non_numeric_or_lossy_vector_conversion_is_rejected(self):
        for matrix in (np.eye(4, dtype=bool), np.eye(4).astype(str), np.eye(4)*(1+4j)):
            with self.subTest(dtype=str(matrix.dtype)), self.assertRaises(ValueError):
                Lexicon.from_vectors(TERMS, CUES, matrix)

    def test_inventory_and_data_invariants(self):
        for words in ((), ('pilot', 'cook'), ('cook', 'cook'), ('a',), ('who',),
                      ('never',), ('claims',), ('word pair',), ('Cook',), ('ß',),
                      ('q'*65,), ('chef',), ['cook']):
            with self.assertRaises(ValueError):
                Lexicon(words, ('chef',), bytes(len(words)))
        for data in (b'', bytes(3), bytes(5), bytes([128, 0, 0, 0]), bytearray(4)):
            with self.assertRaises(ValueError):
                replace(LEX, data=data)
        words = tuple('merit'+chr(97+i//16)+chr(97+i%16) for i in range(257))
        self.assertEqual(len(Lexicon(words[:256], ('chef',), bytes(256)).row('chef')), 256)
        with self.assertRaises(ValueError):
            Lexicon(words, ('chef',), bytes(257))

    def test_roundtrip_binary_newline_hash_and_resealed_corruption(self):
        original = replace(LEX, data=bytes([10, 0, 255, 127]))
        raw = original.pack()
        digest = sha256(raw).hexdigest()
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'projection'
            path.write_bytes(raw)
            self.assertEqual(Lexicon.load(path, digest), original)
            # Changing a valid coefficient should only fail through the pin.
            path.write_bytes(raw[:-1]+b'Q')
            with self.assertRaisesRegex(ValueError, 'unverified'):
                Lexicon.load(path, digest)
            for broken in (raw[:-1], raw+b'X', b' '+raw, raw[:-1]+bytes([128]),
                           raw.replace(b'vw-ef-1', b'vw-ef-2'), b'{}\n'+original.data,
                           b'x'*131073):
                path.write_bytes(broken)
                with self.assertRaises(ValueError):
                    Lexicon.load(path, sha256(broken).hexdigest())


def selector():
    # The solo participant is actor before the verb, recipient after it.
    base = Head((('index 0', 1., 0., 0.), ('index 1', 0., 1., 0.)), .25, True)
    roles = Head((('direct post near True', 1., 0., 0.),
                  ('direct post near single', 0., 1., 0.),
                  ('direct pre near True', 0., 1., 0.),
                  ('direct pre near single', 1., 0., 0.)), .25, True)
    ext = Extension(base, roles, (('former', 'latter', 'ordinal'),), 'linked')
    return Selector(Open(ext, parallel=True), Gate((('bias', 1.),)))


class AliasRoutingTest(unittest.TestCase):
    def setUp(self):
        self.model = AliasHead(selector(), LEX)

    def test_both_directions_descriptor_order_and_name_permutations(self):
        for a, b, c in permutations(NAMES):
            for x, y in permutations(TERMS):
                prefix = f'With {a} as the {x} and {b} as the {y} '
                for cue, term in (('chef', 'cook'), ('aviator', 'pilot')):
                    who = a if x == term else b
                    for tail, actor, recipient in ((f'{c} greets the {cue}', c, who),
                                                    (f'the {cue} greets {c}', who, c)):
                        frame = parse(prefix+tail, NAMES)
                        expected = actor, 'greets', recipient
                        self.assertEqual(self.model.infer(frame), (expected, 'alias'))
                        self.assertEqual(self.model.predict(frame), expected)
                        self.assertIn(cue, frame.tokens)

    def test_intake_filters_other_pairs_and_unregistered_people(self):
        roles = RoleReader.fit([('Kay sees Tom', 'Kay', 'sees', 'Tom')])
        guard = Guarded(Reader(roles, Neighbors({'L unused': (1, 0)})), Veto())
        intake = Intake(Bound(guard, self.model, frozenset(NAMES), frozenset(TERMS)))
        for pair in permutations(NAMES, 2):
            expected = (None, 'other') if 'Lara' in pair else (('Omar', 'greets', 'Emil'), 'named')
            self.assertEqual(intake.route(TEXT, pair), expected)
        self.assertEqual(intake.route(TEXT.replace('Lara', 'Ivo'), ('Emil', 'Omar')),
                         (None, 'invalid'))

    def test_operator_and_unknowns_cannot_reach_fallback(self):
        with patch.object(Selector, 'infer', side_effect=AssertionError('unexpected fallback')):
            for word in ('never', 'without', 'instead'):
                frame = parse(TEXT.replace('chef', word), NAMES)
                self.assertEqual(self.model.infer(frame), (None, 'operator'))
            for text in (TEXT.replace('chef', 'visitor'), TEXT.replace('pilot', 'cook'),
                         TEXT.replace('pilot', 'visitor')):
                self.assertEqual(self.model.infer(parse(text, NAMES)), (None, 'unresolved'))
            tied = replace(self.model, lexicon=replace(LEX, data=bytes([100]*4)))
            self.assertEqual(tied.infer(parse(TEXT, NAMES)), (None, 'unresolved'))

    def test_delegation_and_no_retry_on_low_role_margin(self):
        for text in (TEXT.replace('chef', 'cook'), TEXT.replace('greets', 'quietly greets'),
                     'Emil greets Lara near Omar'):
            frame = parse(text, NAMES)
            expected = self.model.parent.infer(frame)
            self.assertIsNotNone(expected[0])
            self.assertEqual(self.model.infer(frame), expected)
        expert = self.model.parent.expert
        neutral = Head((('member True', 0., 0., 0.),), .25, True)
        silent = replace(expert, parent=replace(expert.parent, extra=neutral))
        model = replace(self.model, parent=replace(self.model.parent, expert=silent))
        self.assertEqual(model.infer(parse(TEXT, NAMES)), (None, 'unresolved'))

    def test_existing_ordinal_reader_keeps_authority_inside_alias_syntax(self):
        parent = self.model.parent
        weights = Head((('member 0 former', 1., 0., 0.),
                        ('member 1 latter', 1., 0., 0.),
                        ('member single', 0., 1., 0.)), .25, True)
        ext = replace(parent.expert.parent, extra=weights)
        prior = replace(parent, expert=replace(parent.expert, parent=ext))
        model = AliasHead(prior, LEX)
        for word, actor in (('former', 'Emil'), ('latter', 'Lara')):
            text = TEXT.replace('Omar greets the chef', f'the {word} greets Omar')
            frame = parse(text, NAMES)
            expected = (actor, 'greets', 'Omar'), 'known'
            self.assertEqual(prior.infer(frame), expected)
            self.assertEqual(model.infer(frame), expected)

    def test_reserved_markers_cannot_be_terms_or_cues(self):
        for terms, cues in ((('former', 'pilot'), CUES), (TERMS, ('chef', 'latter'))):
            with self.assertRaises(ValueError):
                AliasHead(selector(), Lexicon(terms, cues, bytes(4)))
