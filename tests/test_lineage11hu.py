from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

import lineage11hu as lab
from vibeweights.lineage11hu import Ledger, Pupil
from vibeweights.specialists11gh import Expert

# Use the local vector plus the mean of normalized foreign rows, in GP2 units.
FIT = (1, 0, 0, 1, 0, 0, 0, 0, 0, 0)


def pupil(source, x):
    prior = Expert.build(source, source, {'w': (0, 0)})
    return Pupil.teach(prior, (('w', 0),), (('w', x, 1),))


class LineageTests(TestCase):
    def setUp(self):
        rows = ((1, 0), (1, 1), (1, 1), (1, 3))
        roots = tuple(Expert.build(s, s, {'w': row}) for s, row in zip('ABCD', rows, strict=True))
        self.state = Ledger(pupil('R', (1, 1)), roots, (pupil('X', (1, 0)), pupil('Y', (0, 1))))

    def test_partial_rebuild_in_both_orders_against_hand_calculation(self):
        xy = self.state.compose(FIT)
        self.assertEqual(xy.routes, (('w', 'X', ('X', 'A', 'B', 'C')), ('w', 'Y', ('Y', 'D'))))
        # X contributes (1667,333) and Y without B,C contributes (250,1750).
        # Half their normalized sum plus (500,500), rounded to the GP2 grid.
        self.assertEqual(xy.head.weights, (('w', (979, 1021)),))
        yx = self.state.compose(FIT, order='YX')
        self.assertEqual(yx.head.weights, (('w', (1104, 896)),))
        self.assertEqual(yx.routes[-1][2], ('X', 'A'))
        self.assertEqual(self.state.compose(FIT, 'reject').head.weights, (('w', (1334, 667)),))
        double = self.state.compose(FIT, 'double')
        self.assertEqual(double.head.weights, (('w', (1021, 979)),))
        with self.assertRaises(ArithmeticError):
            lab.check(double)

    def test_unaccepted_row_cannot_block_a_later_contributor(self):
        other = replace(self.state, receiver=pupil('R', (-1, 1)))
        result = other.compose(FIT)
        self.assertEqual(result.routes, (('w', 'Y', ('Y', 'B', 'C', 'D')),))
        self.assertEqual(result, other.withdraw('X').compose(FIT))

    def test_revocation_reassigns_and_preserves_own_lesson_even_with_no_roots(self):
        state = self.state
        original = state.pack()
        self.assertEqual(state.withdraw('X').compose(FIT).routes[0][-1], ('Y', 'B', 'C', 'D'))
        for source in 'BCADXY':
            state = state.withdraw(source)
            with self.assertRaises(ValueError):
                state.withdraw(source)
            self.assertIs(state.receiver, self.state.receiver)
            if source == 'D':
                self.assertEqual(state.compose(FIT).routes, (('w', 'X', ('X',)), ('w', 'Y', ('Y',))))
        self.assertEqual(state.compose(FIT).head.weights, (('w', (1, 1)),))
        self.assertEqual(self.state.pack(), original)
        left = self.state.withdraw('C').withdraw('X')
        self.assertEqual(left, self.state.withdraw('X').withdraw('C'))

    def test_renew_current_votes_without_erasing_older_training(self):
        old = self.state.relays[0]
        renewed = Pupil.teach(old.local, old.counts, (('w', (1, 1), -1),))
        self.assertEqual(renewed.local.weights, (('w', (0, -1)),))
        self.assertFalse(renewed.supports('w', (1, 0)))
        self.assertTrue(old.supports('w', (1, 0)))
        for batch in ((), (('w', (0, 1), 0),), (('w', (1,), 1),)):
            with self.assertRaises(ValueError):
                Pupil.teach(old.local, old.counts, batch)
        with self.assertRaises(ValueError):
            replace(old, counts=(('w', 0),))

    def test_ambiguous_lineage_wrong_shape_and_unknown_mode_fail_closed(self):
        root = self.state.roots[0]
        for roots in ((root, root), self.state.roots[::-1], (replace(root, origin='B'),),
                      (Expert.build('AB', 'AB', {'w': (1, 1)}),),
                      (Expert.build('A', 'A', {'w': (1,)}),)):
            with self.subTest(roots=roots), self.assertRaises(ValueError):
                replace(self.state, roots=roots)
        with self.assertRaises(ValueError):
            replace(self.state, receiver=self.state.relays[1])
        disguised = replace(self.state.receiver.local, origin='B')
        with self.assertRaises(ValueError):
            replace(self.state, receiver=replace(self.state.receiver, local=disguised))
        for mode, order in (('partial', 'XX'), ('partial', 'Y'), ('wrong', 'XY')):
            with self.assertRaises(ValueError):
                self.state.compose(FIT, mode, order)

    def test_real_survey_and_isolated_application_with_development_seed(self):
        with patch.object(lab, 'STARTS', (28998,)):
            report = lab.run((28998,))
        self.assertEqual(report['cuts'], 24)
        first, later = report['rows']
        self.assertNotEqual(first[7], later[7])
        for row in (first, later):
            self.assertEqual(len(row[-1]), 8)
            self.assertTrue(all(v[2] for v in row[6]))
            for x, y in row[7]:
                self.assertEqual(x & y & 65535, 0)
                self.assertEqual(x & 0x8888, 0)
                self.assertEqual(y & 0x1111, 0)
            self.assertLess(row[4], 5000)
        self.assertNotEqual(report['replay'], report['revoked'])

    def test_bad_or_repeated_starts_are_rejected_before_learning(self):
        for seeds in ((), (29200, 29200), (29296,), (True,), (29200.0,)):
            with self.assertRaises(ValueError):
                lab.run(seeds)
