"""Independent numerical checks of the three-person reader, with invented examples only."""
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from vibeweights.triad11du import Head, parse, rank


PEOPLE = ('Iko', 'Ema', 'Teo')


def examples():
    return [(parse(t, PEOPLE), 'Iko', 'Ema') for t in
            ('Iko helps Ema near Teo', 'By Teo Iko helps Ema')]


def primal_solution():
    # Hand-labelled positional channels, in mention order. No production feature,
    # design or target helper. Solve the augmented primal least squares by SVD.
    observations = [
        ('before', 1.5, 0, 0, 1), ('after', 1.5, 0, 0, 1), ('after', .5, 1, 2, 1),
        ('before', .75, 1, 1, 2), ('before', 1.5, 0, 0, 2), ('after', 1.5, 0, 0, 2)]
    rows = []
    for i, (side, near, inside, gap, count) in enumerate(observations):
        rows.append({f'index {i%3}': .7, side: 1., 'near '+side: near,
                     f'between {side} {inside}': 1., f'gap {side} {gap}': .6,
                     f'order {i%3} {count}': .8})
    keys = sorted(set().union(*rows))
    x = np.array([[r.get(k, 0.) for k in keys] for r in rows])
    center = np.kron(np.eye(2), np.eye(3)-np.ones((3, 3))/3)
    x = center @ x
    y = center @ np.eye(3)[[0, 1, 2, 2, 0, 1]]
    a = np.vstack((x, np.sqrt(2)*np.eye(len(keys))))
    b = np.vstack((y, np.zeros((len(keys), 3))))
    return keys, x, np.linalg.lstsq(a, b, rcond=None)[0]


class NumericalContract(unittest.TestCase):
    def test_primal_fit_centered_scores_and_reversed_labels(self):
        keys, x, coefficients = primal_solution()
        data = examples()
        direct = Head.fit(data, context=False)
        reverse = Head.fit([(frame, b, a) for frame, a, b in data], context=False)
        self.assertEqual([w[0] for w in direct.weights], keys)
        np.testing.assert_allclose([w[1:] for w in direct.weights], coefficients,
                                   rtol=0, atol=5.1e-11)
        expected = (x @ np.round(coefficients, 10)).reshape(2, 3, 3)
        for (frame, a, b), matrix in zip(data, expected, strict=True):
            np.testing.assert_allclose(direct.scores(frame), matrix, rtol=0, atol=1e-12)
            np.testing.assert_allclose(reverse.scores(frame), matrix[:, [1, 0, 2]],
                                       rtol=0, atol=1e-12)
            self.assertEqual(direct.predict(frame), (a, 'helps', b))
            self.assertEqual(reverse.predict(frame), (b, 'helps', a))
        self.assertEqual(direct.pack(), Head.fit(reversed(data), context=False).pack())

    def test_context_is_applied_and_learned_decisions_survive_storage(self):
        frame = examples()[0][0]
        weights = (('around ^ *', 1., 0., 0.), ('inside near', 0., 0., 2.),
                   ('left *', 0., 1., 0.))
        expected = np.diag([.6, 1.3, .9])
        np.testing.assert_allclose(Head(weights, 0., True).scores(frame),
                                   expected-expected.mean(axis=0), rtol=0, atol=1e-14)
        np.testing.assert_array_equal(Head(weights, 0., False).scores(frame), np.zeros((3, 3)))
        with TemporaryDirectory() as work:
            path = Path(work)/'learned.vw'
            raw = Head.fit(examples()).pack()
            path.write_bytes(raw)
            restored = Head.load(path, sha256(raw).hexdigest())
            self.assertTrue(restored.context)
            self.assertEqual(restored.predict(parse('By Fer Paz lifts Nim', ('Paz', 'Nim', 'Fer'))),
                             ('Paz', 'lifts', 'Nim'))

    def test_global_assignment_and_runner_up(self):
        # Start from assignments of roles to rows, the inverse of rank's output.
        for bits in product((0., 1.), repeat=9):
            x = np.reshape(bits, (3, 3))
            totals = {}
            for roles in product(range(3), repeat=3):
                if len(set(roles)) == 3:
                    totals[roles] = x[0, roles[0]] + x[1, roles[1]] + x[2, roles[2]]
            winner, second = sorted(totals.values(), reverse=True)[:2]
            order, gap = rank(x)
            self.assertEqual(sorted(order), [0, 1, 2])
            self.assertEqual(totals[tuple(order.index(i) for i in range(3))], winner)
            self.assertEqual(gap, winner-second)
        # Greedy actor selection would take row 0, stranding the recipient.
        order, gap = rank([[9., 10., 0.], [8., 0., 0.], [0., 0., 7.]])
        self.assertEqual((order, gap), ((1, 0, 2), 9.))
        for bad in [np.eye(4), np.zeros((3, 2)), np.eye(3)*np.nan]:
            with self.assertRaises(ValueError):
                rank(bad)

    def test_threshold_equality_ties_and_hazard(self):
        frame = examples()[0][0]
        # Two exact unit bonuses. Dropping one leaves a gap of precisely one.
        weights = (('after', 0., 0., 0.), ('before', 1., 0., 0.),
                   ('between after 0', 0., 1., 0.))
        self.assertIsNone(Head(weights[:2], 0., False).predict(frame))
        self.assertIsNone(Head(weights, 1., False).predict(frame))
        decisive = Head(weights, .99, False)
        self.assertEqual(decisive.predict(frame), ('Iko', 'helps', 'Ema'))
        uncertain = parse('Perhaps Iko helps Ema near Teo', PEOPLE)
        np.testing.assert_array_equal(decisive.scores(frame), decisive.scores(uncertain))
        self.assertIsNone(decisive.predict(uncertain))
        small = weights[:2]+(('between after 0', 0., 1e-9, 0.),)
        self.assertIsNone(Head(small, 0., False).predict(frame))

    def test_unseen_names_and_predicate_roster_order_and_role_swap(self):
        names = ('Fez', 'Pru', 'Liv')
        for context in (True, False):
            model = Head.fit(examples(), context=context)
            for a, b, c in permutations(names):
                for roster in permutations(names):
                    frame = parse(f'By {c} {a} greets {b}', roster)
                    self.assertEqual(model.predict(frame), (a, 'greets', b))
                    np.testing.assert_array_equal(model.scores(frame),
                                                  model.scores(examples()[1][0]))

    def test_canonical_bytes_and_rejection_even_with_recomputed_hash(self):
        raw = (b'{"schema":"vw-du-1","context":false,"margin":0.5,'
               b'"weights":[["after",0.0,1.0,0.0],["before",1.0,0.0,0.0]]}')
        with TemporaryDirectory() as work:
            path = Path(work)/'head.vw'
            path.write_bytes(raw)
            pin = sha256(raw).hexdigest()
            model = Head.load(path, pin)
            self.assertEqual(model.pack(), raw)
            self.assertEqual(model.margin, .5)
            path.write_bytes(raw.replace(b'0.5', b'0.6'))
            with self.assertRaises(ValueError):
                Head.load(path, pin)
            for bad in [raw+b' ', raw.replace(b'vw-du-1', b'vw-du-2'),
                        raw.replace(b'after', b'before'), raw.replace(b'after', b'right'),
                        raw.replace(b'false', b'0'), raw.replace(b'0.5', b'1e999'),
                        raw.replace(b'0.5', b'0.5,"margin":0.5'),
                        raw.replace(b'1.0', b'1000001.0')]:
                path.write_bytes(bad)
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    Head.load(path, sha256(bad).hexdigest())


if __name__ == '__main__':
    unittest.main()
