"""Small signed matrices and controlled role weights, independent of donor output."""
from dataclasses import replace
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from vibeweights.alias11ef import AliasHead, Lexicon
from vibeweights.attribute11ea import Open
from vibeweights.mutual11ef2 import Bank, Links
from vibeweights.reference11dz import Extension
from vibeweights.select11eb import Gate, Selector
from vibeweights.triad11du import Head, parse


A = Links(('author', 'child', 'farmer'), ('kid', 'writer'), ((0, 1), (1, 0)))
B = Links(('bike', 'car'), ('auto', 'bicycle'), ((0, 1), (1, 0)))
NAMES = ('Ira', 'Uma', 'Lee')


def matrix(rows):
    return Lexicon(A.terms, A.cues, bytes(v % 256 for row in rows for v in row))


class MutualTest(TestCase):
    def test_thresholds_in_both_axes(self):
        # The winner must clear the absolute floor and BOTH gaps. The last
        # column competes even when the question mentions only the first two.
        for high, row_gap, col_gap in product((12, 13, 127), (0, 5, 6), (0, 5, 6)):
            with self.subTest(high=high, row=row_gap, column=col_gap):
                lex = matrix(((-127, high, high-row_gap), (-127, high-col_gap, -127)))
                links = Links.distil(lex)
                expected = ((0, 1),) if high >= 13 and row_gap == col_gap == 6 else ()
                self.assertEqual(links.pairs, expected)
                for x, y in permutations(A.terms[:2]):
                    self.assertEqual(links.choose('kid', x, y), 'child' if expected else None)
        self.assertEqual(Links.distil(matrix(((-1, -127, -80), (-127, -2, 0)))).pairs, ())

    def test_outside_competitor_and_nonreciprocal_preference(self):
        lex = matrix(((1, 55, 80), (88, 2, -127)))
        self.assertEqual(lex.choose('kid', 'author', 'child'), 'child')
        links = Links.distil(lex)
        self.assertEqual(links.pairs, ((0, 2), (1, 0)))
        self.assertIsNone(links.choose('kid', 'author', 'child'))
        self.assertEqual(links.choose('kid', 'farmer', 'child'), 'farmer')
        # A stronger rival in this column can itself prefer another column.
        # Removing that rival after its own match would create a spurious link.
        collision = matrix(((0, 54, 2), (96, 71, 3)))
        self.assertEqual(Links.distil(collision).pairs, ((1, 0),))
        with self.assertRaises(ValueError):
            Links.distil(links)

    def test_transpose_and_permute_scores(self):
        rows = ((-127, 17, -10), (94, 1, 0))
        self.assertEqual(Links.distil(matrix(rows)), A)
        for ri in permutations(range(2)):
            for ci in permutations(range(3)):
                permuted = matrix(tuple(tuple(rows[i][j] for j in ci) for i in ri))
                expected = tuple((k, ci.index(1-i)) for k, i in enumerate(ri))
                self.assertEqual(Links.distil(permuted).pairs, expected)
        transpose = Lexicon(A.cues, A.terms, bytes(x % 256 for col in zip(*rows) for x in col))
        self.assertEqual(Links.distil(transpose).pairs, ((0, 1), (1, 0)))

    def test_common_keeps_only_exact_shared_pairs(self):
        different = replace(A, pairs=((0, 2), (1, 0)))
        agreed = replace(A, pairs=((1, 0),))
        self.assertEqual(A.common(different), agreed)
        self.assertEqual(different.common(A), agreed)
        self.assertEqual(agreed.common(agreed), agreed)
        self.assertEqual(A.common(replace(A, pairs=((0, 0), (1, 1)))).pairs, ())
        for other in (replace(A, cues=('boy', 'writer')),
                      replace(A, terms=('author', 'child', 'tutor')), Bank((A,))):
            with self.assertRaises(ValueError):
                A.common(other)

    def test_bank_rejects_all_overlap_directions_even_for_unlinked_words(self):
        for units in ((), [A], (A, A), (A, matrix(((1, 2, 3), (4, 5, 6))))):
            with self.assertRaises(ValueError):
                Bank(units)
        for word in ('farmer', 'writer'):
            for extra in (Links((word,), ('zebra',), ()), Links(('zebra',), (word,), ())):
                with self.assertRaises(ValueError):
                    Bank((A, extra))

    def test_indices_and_vocabulary(self):
        for pairs in (((0, 1), (1, 1)), ((0, 0), (0, 2)), A.pairs[::-1],
                      ((True, 1),), ((0, False),), ((2, 1),), ((1, 3),),
                      ((-1, 1),), ((0, -1),), ((0,),), ([0, 1],), list(A.pairs)):
            with self.assertRaises(ValueError):
                replace(A, pairs=pairs)
        for cues in (('kid', 'kid'), ('child', 'kid'), ('kid', 'never'),
                     ('kid', 'with'), ('kid', 'talks'), A.cues[::-1], ()):
            with self.assertRaises(ValueError):
                replace(A, cues=cues)

    def test_pins_and_resealed_corruption(self):
        raw = A.pack()
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'links'
            path.write_bytes(raw)
            self.assertEqual(Links.load(path, sha256(raw).hexdigest()), A)
            path.write_bytes(B.pack())
            with self.assertRaisesRegex(ValueError, 'unverified'):
                Links.load(path, sha256(raw).hexdigest())
            for bad in (b'[]', b'null', b'{}', raw+b' ', b'x'*65537,
                        raw.replace(b'vw-ef2-1', b'vw-ef2-9'),
                        raw.replace(b'[0,1]', b'[0,0]'), raw.replace(b'[1,0]', b'[true,0]'),
                        raw.replace(b'[1,0]', b'1'), raw.replace(b'"terms":', b'"terms":[],"terms":'),
                        b'{"pairs":'+b'['*20000+b']'*20000+b'}'):
                with self.subTest(size=len(bad), prefix=bad[:50]):
                    self.assertNotEqual(bad, raw)
                    path.write_bytes(bad)
                    with self.assertRaises(ValueError):
                        Links.load(path, sha256(bad).hexdigest())


class BankRoutingTest(TestCase):
    def setUp(self):
        # Separate local test weights identify the referred person and the
        # unpaired person directly from their position relative to the verb.
        basis = Head((('index 0', 1., 0., 0.), ('index 1', 0., 1., 0.)), .1, True)
        roles = Head((('ref post True', 0., 1., 0.), ('ref post single', 1., 0., 0.),
                      ('ref pre True', 1., 0., 0.), ('ref pre single', 0., 1., 0.)), .1, True)
        ext = Extension(basis, roles, (('former', 'latter', 'ordinal'),), 'linked')
        self.parent = Selector(Open(ext, parallel=True), Gate((('bias', 1.),)))
        self.head = AliasHead(self.parent, Bank((A, B)))

    def test_reorder_withdraw_restore_and_exchange_participants(self):
        swapped = replace(self.head, lexicon=Bank((B, A)))
        withdrawn = replace(self.head, lexicon=Bank((A,)))
        restored = replace(withdrawn, lexicon=Bank(withdrawn.lexicon.units+(B,)))
        for a, b, c in permutations(NAMES):
            for unit, cue, target in ((A, 'kid', 'child'), (A, 'writer', 'author'),
                                      (B, 'auto', 'car'), (B, 'bicycle', 'bike')):
                for x, y in permutations(unit.terms[:2]):
                    who = a if x == target else b
                    prefix = f'with {a} as the {x} and {b} as the {y} '
                    for tail, u, v in ((f'{c} sees the {cue}', c, who),
                                       (f'the {cue} sees {c}', who, c)):
                        f = parse(prefix+tail, NAMES)
                        expected = ((u, 'sees', v), 'alias')
                        for model in (self.head, swapped, restored):
                            self.assertEqual(model.infer(f), expected)
                        self.assertEqual(withdrawn.infer(f), expected if unit is A
                                         else (None, 'unresolved'))

    def test_no_cross_unit_selection_or_fallback(self):
        for x, y, cue in (('author', 'car', 'writer'), ('child', 'bike', 'bicycle'),
                          ('author', 'child', 'auto'), ('bike', 'car', 'kid'),
                          ('child', 'child', 'kid'), ('author', 'farmer', 'kid'),
                          ('author', 'child', 'guest')):
            for first, second in ((x, y), (y, x)):
                text = f'with Ira as the {first} and Lee as the {second} Uma sees the {cue}'
                self.assertEqual(self.head.infer(parse(text, NAMES)), (None, 'unresolved'))
        blocked = 'with Ira as the author and Lee as the child Uma never sees the kid'
        self.assertEqual(self.head.infer(parse(blocked, NAMES)), (None, 'operator'))

    def test_reserved_markers_in_later_units_and_bare_links(self):
        for bad in (A, Bank((A, Links(('former',), ('zebra',), ()))),
                    Bank((A, Links(('zebra',), ('latter',), ())))):
            with self.assertRaises(ValueError):
                AliasHead(self.parent, bad)
